"""Prepare a retrospective, fixed-position comparison of two OBD arms.

The CLI supplies a frozen configuration. Only the source arm is returned for
cross-fitting. Opposite-arm outcomes remain aggregate evaluation evidence.
"""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from .config import ROOT, Config
from .estimators import policy
from .storage import digest, read

PRIOR = "81a54fbdc184021ccc62ab97de81ec35461c032e3d7f99ccaa0a9745f732d251"
POSITIONS = {"1": 0, "2": 1, "3": 2}
ARMS = ("random", "bts")


class MissingPolicy(FileNotFoundError):
    """Random-to-BTS needs the isolated export."""


def _source(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing {path}. Prepare the canonical OBD layout with compat/fetch_sample.py or see https://research.zozo.com/data.html"
        )
    with path.open("rb") as f:
        checksum = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(path=str(path), sha256=checksum, bytes=path.stat().st_size)


def _items(path: Path) -> pd.DataFrame:
    items = pd.read_csv(path)
    if "item_id" not in items or not pd.api.types.is_integer_dtype(items.item_id):
        raise ValueError(f"{path}: expected integer item IDs")
    items = items.set_index("item_id").sort_index().filter(regex=r"^item_feature_\d+$")
    if not items.index.is_unique or items.empty or len(items) < 2 or items.isna().any().any():
        raise ValueError(f"{path}: missing item features or item universe")
    return items


def _chunks(path: Path, c: Config, arm: str, ids: list[int]):
    """Two streaming passes keep memory independent of total file size."""
    fields = {"timestamp", "position", "item_id", "click", "propensity_score"}
    optional = {"campaign", "behavior_policy", "impression_id", "session_id"}
    headers = set(pd.read_csv(path, nrows=0).columns)
    users = sorted(
        k
        for k in headers
        if k.startswith("user_feature_") and k.removeprefix("user_feature_").isdigit()
    )
    if not fields <= headers or not users:
        raise ValueError(f"{path}: incomplete OBD schema")
    with pd.read_csv(
        path, chunksize=50000, usecols=sorted(fields | set(users) | (headers & optional))
    ) as reader:
        for data in reader:
            if data.isna().any().any():
                raise ValueError(f"{path}: missing values in required fields")
            for key, value in (("campaign", c.obd.campaign), ("behavior_policy", arm)):
                if key in data and not (data[key] == value).all():
                    raise ValueError(f"{path}: incompatible {key}")
            if not data.item_id.isin(ids).all() or not data.position.isin([1, 2, 3]).all():
                raise ValueError(f"{path}: invalid item or position")
            if (
                not data.click.isin([0, 1]).all()
                or not data.propensity_score.between(0, 1, inclusive="right").all()
            ):
                raise ValueError(f"{path}: invalid click or propensity")
            if arm == "random" and not np.allclose(
                data.propensity_score,
                1 / len(ids),
                rtol=0,
                atol=c.diagnostics.policy_probability_tolerance,
            ):
                raise ValueError(f"{path}: Random probabilities disagree with item universe")
            data["raw_timestamp"] = data.timestamp
            data["timestamp"] = pd.to_datetime(data.timestamp, format="mixed")
            if data.timestamp.isna().any():
                raise ValueError(f"{path}: invalid timestamp")
            data["position"] = data.position.astype(int) - 1
            yield data.rename(columns={k: "x_" + k for k in users})


def _bounds(path: Path, c: Config, arm: str, ids: list[int], counts: dict) -> tuple:
    starts, ends, positions = [], [], set()
    raw = selected = 0
    for frame in _chunks(path, c, arm, ids):
        raw += len(frame)
        positions.update(frame.position.unique())
        rows = frame.loc[frame.position == c.obd.position]
        selected += len(rows)
        if len(rows):
            starts.append(rows.timestamp.min())
            ends.append(rows.timestamp.max())
    if not starts or positions != {0, 1, 2}:
        raise ValueError(f"{path}: expected raw positions 1,2,3 and selected position")
    counts[arm + "_raw"] = raw
    counts[arm + "_at_position"] = selected
    return min(starts), max(ends)


def _sample(
    path: Path,
    c: Config,
    arm: str,
    ids: list[int],
    counts: dict,
    seed: int,
    start: pd.Timestamp,
    end: pd.Timestamp,
    file_hash: str,
    indexed_frame: pd.DataFrame | None = None,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    limit = c.obd.row_limit_per_arm
    eligible = 0
    sample = pd.DataFrame()
    if indexed_frame is not None:
        sample = indexed_frame.loc[indexed_frame.timestamp.between(start, end)]
        eligible = len(sample)
    else:
        for frame in _chunks(path, c, arm, ids):
            frame = frame.loc[
                (frame.position == c.obd.position) & frame.timestamp.between(start, end)
            ]
            if frame.empty:
                continue
            eligible += len(frame)
            # Keeping the smallest independent random priorities gives uniform
            # sampling without replacement, even for a multi-chunk input.
            frame = frame.assign(priority=rng.random(len(frame)))
            sample = pd.concat([sample, frame]).nsmallest(limit, "priority")
    if sample.empty:
        raise ValueError(f"{path}: no eligible observations")
    counts[arm + "_missing_required"] = 0
    counts[arm + "_eligible"] = eligible
    counts[arm + "_sampled"] = len(sample)
    if indexed_frame is None:
        sample = sample.drop(columns="priority")
        sample["row_id"] = [f"{arm}-{file_hash}-{i}" for i in sample.index]
    sample = sample.sort_values("timestamp", kind="stable")
    sample["action"] = pd.Index(ids).get_indexer(sample.item_id)
    sample["group"] = sample.timestamp.dt.floor(c.model.group_frequency)
    sample["behavior_policy"] = pd.Categorical.from_codes(
        np.zeros(len(sample), dtype="int8"), [arm]
    )
    sample["campaign"] = pd.Categorical.from_codes(
        np.zeros(len(sample), dtype="int8"), [c.obd.campaign]
    )
    for key in ("session_id", "impression_id"):
        if key in sample:
            if (
                sample.groupby(key)
                .timestamp.apply(lambda s: s.dt.floor(c.inference.block_duration).nunique())
                .max()
                > 1
            ):
                raise ValueError(f"{key} spans blocks, requires cluster resampling")
    counts[arm + "_clicks"] = int(sample.click.sum())
    return sample.rename(columns={"click": "reward", "propensity_score": "pscore"}).reset_index(
        drop=True
    )


def _target(c: Config, ids: list[int], bts: pd.DataFrame) -> tuple[np.ndarray, dict]:
    o = c.obd
    artifact, metadata = ROOT / o.policy_artifact, ROOT / o.policy_metadata
    if not artifact.is_file() or not metadata.is_file():
        raise MissingPolicy(
            "Missing BTS artifact. Run .venv-obp/bin/python scripts/export_bts_policy.py with the matching --config"
        )
    meta = read(metadata)
    required = dict(
        item_ids=ids,
        positions=[0, 1, 2],
        campaign=o.campaign,
        obp="0.5.7",
        seed=o.bts_monte_carlo_seed,
        simulations=o.bts_monte_carlo_simulations,
        prior_sha256=PRIOR,
        artifact_sha256=_source(artifact)["sha256"],
    )
    if (
        ids != list(range(len(ids)))
        or any(meta.get(k) != v for k, v in required.items())
        or not meta.get("created_at")
        or not isinstance(meta.get("check_seed"), int)
        or meta["check_seed"] == meta["seed"]
    ):
        raise ValueError("BTS export identity, provenance or action order mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        tables = []
        for key in ("policy", "check"):
            if key not in arrays or arrays[key].shape != (len(ids), 3):
                raise ValueError("Invalid BTS table dimensions")
            tables.append(
                policy(arrays[key].T, 3, len(ids), c.diagnostics.policy_probability_tolerance)
            )
    target = tables[0][o.position]
    stability = float(np.abs(tables[0] - tables[1]).max())
    residual = (bts.pscore - target[bts.action.to_numpy()]).abs()
    daily = residual.groupby(bts.group).mean()
    audit = dict(
        export=meta,
        stability_max_abs=stability,
        zero_counts=int((target == 0).sum()),
        max_logged_range_per_item=float(
            (bts.groupby("action").pscore.max() - bts.groupby("action").pscore.min()).max()
        ),
        mean_abs_error=float(residual.mean()),
        max_abs_error=float(residual.max()),
        daily_mae={str(day): float(v) for day, v in daily.items()},
        tolerance=o.policy_match_tolerance_absolute,
        mismatch=bool(max(residual.max(), stability) > o.policy_match_tolerance_absolute),
    )
    return target, audit


def _benchmark(
    c: Config, arms: dict, source: str, opposite: str, seeds: dict, description: str
) -> dict:
    i = c.inference
    draws = {}
    notes = [
        "Observed on-policy comparison with sampling error. Time blocks may still be dependent. No user IDs assumed."
    ]
    approximate = opposite == "bts"
    if approximate:
        notes.append(
            "The deployed BTS policy may differ from the frozen Monte Carlo reconstruction."
        )
    for name, df in arms.items():
        stats = (
            df.groupby(df.timestamp.dt.floor(i.block_duration))
            .reward.agg(["sum", "size"])
            .to_numpy()
        )
        if len(stats) < i.minimum_blocks:
            notes.append(f"{name} has only {len(stats)} time blocks, below {i.minimum_blocks}.")
            continue
        rng = np.random.default_rng(seeds[name + "_benchmark"])
        means = []
        for _ in range(i.bootstrap_replicates):
            total, n = stats[rng.integers(len(stats), size=len(stats))].sum(axis=0)
            means.append(total / n)
        draws[name] = np.array(means)
    if len(draws) == 2:
        draws["difference"] = draws[opposite] - draws[source]
    intervals = []
    for key, quantity in [
        (opposite, "target_value"),
        (source, "reference_value"),
        ("difference", "uplift"),
    ]:
        valid = key in draws
        alpha = (1 - i.confidence_level) / 2
        lo, hi = (
            np.quantile(draws[key], [alpha, 1 - alpha], method=i.quantile_method)
            if valid
            else (None, None)
        )
        intervals.append(
            dict(
                kind="Independent-arm percentile block bootstrap",
                target_quantity=quantity,
                confidence_level=i.confidence_level,
                lower=lo,
                upper=hi,
                status="available" if valid else "unavailable",
                resampling_unit=i.resampling_unit,
                n_replicates=i.bootstrap_replicates,
                n_valid_replicates=i.bootstrap_replicates if valid else 0,
                nuisance_mode="observed_means",
                conditional_on_policy_artifact=False,
                limitations=notes,
            )
        )
    target = float(arms[opposite].reward.mean())
    reference = float(arms[source].reward.mean())
    return dict(
        kind="empirical_on_policy",
        status="approximate" if approximate else "available",
        target_value=target,
        reference_value=reference,
        uplift=target - reference,
        intervals=intervals,
        limitations=notes,
        cohort_description=description,
    )


def _time_gap(
    df: pd.DataFrame, other: pd.DataFrame, split: pd.Timestamp, source: str, opposite: str
) -> tuple[dict, dict]:
    early = df.loc[df.timestamp < split, "reward"]
    late = df.loc[df.timestamp >= split, "reward"]
    after = other.loc[other.timestamp >= split, "reward"]
    ok = all(len(x) for x in (early, late, after))
    gap = float(after.mean() - early.mean()) if ok else None
    audit = dict(split=str(split), n_early=len(early), n_late=len(late), n_opposite_late=len(after))
    if ok:
        audit.update(
            source_early=float(early.mean()),
            source_late=float(late.mean()),
            opposite_late=float(after.mean()),
            concurrent_gap=float(after.mean() - late.mean()),
            combined_shift=float(late.mean() - early.mean()),
        )
    return dict(
        status="available" if ok else "unavailable",
        gap=gap,
        before_description=f"{source} before {split}",
        after_description=f"{opposite} from {split}, descriptive only",
        decomposition=None,
    ), audit


def _indexed(c, ids, files, paths, counts, directory):
    """Read a position index produced by scripts/index_full_obd.py."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    index = read(directory / "index.json")
    arms = {}
    windows = []
    for arm in ARMS:
        entry = index[arm]
        if (
            entry["ids"] != ids
            or entry["position"] != c.obd.position
            or entry["tolerance"] != c.diagnostics.policy_probability_tolerance
            or entry["sha256"] != files[paths[arm]]["sha256"]
        ):
            raise ValueError("Position index does not match source or configuration")
        parts = []
        for filename, checksum in entry["parts"]:
            path = directory / filename
            if path.parent != directory or _source(path)["sha256"] != checksum:
                raise ValueError("Position index part mismatch")
            parts.append(pq.read_table(path, use_threads=False))
        data = pa.concat_tables(parts).to_pandas(use_threads=False)
        del parts
        if (
            not data.row_id.is_unique
            or not data.row_id.between(0, entry["raw"] - 1).all()
            or not (data.position == c.obd.position).all()
        ):
            raise ValueError("Invalid position or source row identities")
        counts[arm + "_raw"] = entry["raw"]
        counts[arm + "_at_position"] = len(data)
        arms[arm] = data
        windows.append((data.timestamp.min(), data.timestamp.max()))
    return arms, windows


def prepare(c: Config, direction: str) -> tuple[pd.DataFrame, np.ndarray, dict, dict, np.ndarray]:
    """Read the two local arms and return only the scoring arm as feedback."""
    o = c.obd
    if not o or direction not in o.directions or o.position not in POSITIONS.values():
        raise ValueError("Expected configured OBD direction and position 0, 1 or 2")
    source, opposite = direction.split("_to_")
    root = ROOT / o.data_dir
    paths = {arm: root / arm / o.campaign / f"{o.campaign}.csv" for arm in ARMS}
    items = {arm: path.with_name("item_context.csv") for arm, path in paths.items()}
    files = {p: _source(p) for p in [*paths.values(), *items.values()]}
    provenance = (
        read(root / "source.json")
        if (root / "source.json").is_file()
        else dict(sample="Local extract, size class unverified")
    )
    if "sha256" in provenance:
        for p, record in files.items():
            if provenance["sha256"].get(str(p.relative_to(root))) != record["sha256"]:
                raise ValueError(f"Sample provenance mismatch for {p}")
    contexts = {arm: _items(p) for arm, p in items.items()}
    ids = contexts[source].index.tolist()
    if ids != contexts[opposite].index.tolist():
        raise ValueError("Inconsistent item universe across arms")
    action_map = [dict(index=i, source_id=str(raw)) for i, raw in enumerate(ids)]
    counts = {}
    indexed = o.row_selection == "all_eligible_indexed"
    if indexed:
        directory = ROOT / "data/processed" / ("position_" + o.campaign)
        frames, windows = _indexed(c, ids, files, paths, counts, directory)
        provenance["index_sha256"] = _source(directory / "index.json")["sha256"]
    else:
        windows = [_bounds(path, c, arm, ids, counts) for arm, path in paths.items()]
    start = max(t[0] for t in windows)
    end = min(t[1] for t in windows)
    if o.time_start is not None:
        low = pd.Timestamp(o.time_start)
        if pd.isna(low) or (low.tz is None) != (start.tz is None):
            raise ValueError("Invalid start time or inconsistent timezone")
        start = max(start, low)
    if o.time_end is not None:
        high = pd.Timestamp(o.time_end)
        if pd.isna(high) or (high.tz is None) != (end.tz is None):
            raise ValueError("Invalid end time or inconsistent timezone")
        end = min(end, high)
    if start >= end:
        raise ValueError("Empty common time window")
    split = start + (end - start) * o.time_split_fraction
    streams = np.random.SeedSequence([c.seed, 2391]).spawn(4)
    seeds = {
        key: int(stream.generate_state(1)[0])
        for key, stream in zip(
            ("random_cap", "bts_cap", "random_benchmark", "bts_benchmark"), streams, strict=True
        )
    }
    arms = {
        arm: _sample(
            path,
            c,
            arm,
            ids,
            counts,
            seeds[arm + "_cap"],
            start,
            end,
            files[path]["sha256"],
            frames.pop(arm) if indexed else None,
        )
        for arm, path in paths.items()
    }
    df, other = arms[source], arms[opposite]
    for arm, rows in arms.items():
        counts[arm + "_blocks"] = rows.timestamp.dt.floor(c.inference.block_duration).nunique()

    warnings = []
    notes = [
        provenance["sample"],
        "Retrospective day-group cross-fitting. No inference of user identity from timestamps. Candidate item features come only from the source arm.",
    ]
    if opposite == "bts":
        target, audit = _target(c, ids, other)
        notes.append(
            f"Approximate BTS reconstruction. Maximum factual probability discrepancy {audit['max_abs_error']:.6g}, independent Monte Carlo difference {audit['stability_max_abs']:.6g}, {audit['zero_counts']} zero counts."
        )
        if audit["mismatch"]:
            warnings.append("Policy discrepancy exceeds prespecified tolerance.")
        if audit["zero_counts"]:
            warnings.append(
                "Monte Carlo zeros restrict the frozen target, without proving zero production support."
            )
        seeds.update(policy=audit["export"]["seed"], policy_check=audit["export"]["check_seed"])
        support = "verified"
        reason = "Random design over canonical items, checked against logged probabilities."
    else:
        target = np.full(len(ids), 1 / len(ids))
        audit = dict(method="Uniform over canonical item universe")
        support = "partial"
        reason = "Factual BTS probabilities cannot verify support for every counterfactual action."
    absent = sorted(set(np.flatnonzero(target > 0).tolist()) - set(df.action))
    if absent:
        warnings.append(
            f"{len(absent)} positive-target items are absent from sampled source actions."
        )
    cohort = dict(
        population=f"{source} arm, campaign {o.campaign}, position {o.position}",
        time_start=start.isoformat(),
        time_end=end.isoformat(),
        time_semantics="Inclusive common window. Source timezone retained where supplied.",
        position=o.position,
        campaign=o.campaign,
    )
    bench = _benchmark(
        c,
        arms,
        source,
        opposite,
        seeds,
        f"{opposite} compared with {source} at {o.campaign} position {o.position}, {start} through {end}, inclusive",
    )
    naive, temporal = _time_gap(df, other, split, source, opposite)
    feedback = dict(
        schema_version="1.0",
        kind="obd",
        n_rows=len(df),
        n_actions=len(ids),
        context_columns=[k for k in df if k.startswith("x_")],
        action_map=action_map,
        position_map=POSITIONS,
        pscore_source="known_logged",
        source_files=list(files.values()),
        cohort=cohort,
        support_assessment=support,
        support_reason=reason,
        transform_history=[
            "Global positions 1..3 to 0..2",
            "All eligible rows in common window. row_id is zero-based CSV record offset within the source arm."
            if indexed
            else "Select fixed position, common window, then seeded row cap",
        ],
        notes=notes,
    )
    metadata = dict(
        **feedback,
        feedback_metadata=feedback,
        action_map_sha256=digest(action_map),
        row_counts=counts,
        seeds=seeds,
        naive=naive,
        temporal=temporal,
        warnings=warnings,
        source_status="policy_mismatch" if audit.get("mismatch") else "completed",
        data_identity=digest([r["sha256"] for r in files.values()]),
        item_context=contexts[source].astype(str).values.tolist(),
        item_feature_names=contexts[source].columns.tolist(),
        provenance=provenance,
        policy_audit=audit,
        absent_target_actions=absent,
    )
    return df, target, bench, metadata, df.timestamp.dt.floor(c.inference.block_duration).array.asi8

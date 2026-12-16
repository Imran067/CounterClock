"""Keep each OBD direction independently auditable, including failed imports."""

import time
from pathlib import Path

import jsonschema

from .config import ROOT, Config
from .experiments import estimand, provenance, publish, unavailable
from .inference import infer, verdict
from .obd import MissingPolicy, prepare
from .storage import destination, digest, read, save


def direction_run(c: Config, name: str, out: Path) -> dict:
    started = time.monotonic()
    source, target = name.split("_to_")
    label = "Frozen BTS approximation" if target == "bts" else "Uniform Random"
    cohort = dict(
        population=source,
        time_start=None,
        time_end=None,
        time_semantics="Common window requested",
        position=c.obd.position,
        campaign=c.obd.campaign,
    )
    dataset = dict(
        kind="obd",
        name=name,
        source_status="missing_data",
        cohort=cohort,
        n_actions=None,
        action_map_sha256=None,
        pscore_source="known_logged",
        notes=[],
    )
    identity, counts, streams = "unavailable", {}, {}
    errors = []
    try:
        df, p, benchmark, meta, blocks = prepare(c, name)
        cohort = meta["cohort"]
        dataset.update(
            {
                k: meta[k]
                for k in ["cohort", "source_status", "n_actions", "action_map_sha256", "notes"]
            }
        )
        identity = digest([meta["data_identity"], meta["policy_audit"]])
        counts, streams = meta["row_counts"], meta["seeds"]
        naive = meta["naive"]
        save(out / "audit.json", meta)
        jsonschema.validate(
            meta["feedback_metadata"], read(ROOT / "schemas/feedback-metadata.schema.json")
        )
        save(out / "feedback.json", meta["feedback_metadata"])
        df.to_parquet(out / "observed.parquet", index=False)
        df.attrs["item_context"] = meta["item_context"]
        results, diagnostics, decision, table, folds = infer(df, p, None, c, meta, blocks)
        table.to_parquet(out / "scores.parquet", index=False)
        save(out / "fold_manifest.json", folds)
        status = "completed"
    except Exception as exc:
        status = "blocked" if isinstance(exc, FileNotFoundError) else "failed"
        code = (
            "missing_policy_artifact"
            if isinstance(exc, MissingPolicy)
            else "missing_data"
            if status == "blocked"
            else "invalid_data"
            if isinstance(exc, ValueError)
            else "computation_failed"
        )
        dataset["source_status"] = code
        message = f"{type(exc).__name__}: {exc}"
        errors = [
            dict(
                code=code,
                message=message,
                remedy="Check both campaign directories and BTS export per docs/05_OBD_PROTOCOL.md.",
            )
        ]
        results = []
        diagnostics = dict(
            support_assessment="unknown",
            support_reason=message,
            n_rows=0,
            n_positive_rewards=0,
            target_weights=None,
            reference_weights=None,
            thresholds=c.diagnostics.model_dump(),
            warnings=[message],
        )
        decision = verdict([], [message])
        naive = dict(
            status="unavailable",
            gap=None,
            before_description=source,
            after_description=target,
            decomposition=None,
        )
        benchmark = dict(
            kind="unavailable",
            status="unavailable",
            target_value=None,
            reference_value=None,
            uplift=None,
            intervals=[],
            limitations=[message],
            cohort_description="Unavailable",
        )
    prov = provenance(c, identity, counts, started)
    prov["seeds"].update(streams)
    return publish(
        out,
        c,
        status=status,
        provenance=prov,
        dataset=dataset,
        estimand=estimand(c, cohort, label, source + " observed logger"),
        estimates=results,
        diagnostics=diagnostics,
        benchmark=benchmark,
        naive=naive,
        sensitivity=unavailable("not_supported", "Binary synthetic analysis excludes OBD."),
        verdict=decision,
        errors=errors,
    )


def obd_run(c: Config, out: Path, overwrite: bool = False) -> list:
    if not c.obd:
        raise ValueError("Expected OBD configuration")
    destination(out, overwrite)
    records = []
    for direction in c.obd.directions:
        folder = out / direction
        folder.mkdir(exist_ok=True)
        record = direction_run(c, direction, folder)
        records.append(
            dict(
                direction=direction,
                path=f"{direction}/run.json",
                status=record["status"],
                errors=record["errors"],
            )
        )
        save(out / "manifest.json", records)
    return records

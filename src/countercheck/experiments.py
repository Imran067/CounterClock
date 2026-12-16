"""Freeze learner outputs before consulting the evaluator."""

import json
import platform
import subprocess
import time
from importlib.metadata import distributions
from pathlib import Path

import jsonschema
import numpy as np
import pandas as pd

from .config import ROOT, Config
from .inference import infer
from .storage import destination, digest, now, read, save, sha, simulate
from .synthetic import seeds


def code_hash() -> str:
    return sha(
        b"".join(f.read_bytes() for f in sorted(Path(__file__).parent.glob("*.py")))
        + (ROOT / "uv.lock").read_bytes()
    )


def provenance(c: Config, identity: str, counts: dict, started: float) -> dict:
    rev = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    ).stdout.strip()
    return dict(
        created_at=now(),
        config_sha256=digest(c.model_dump()),
        code_identity=f"{rev} source {code_hash()}",
        data_identity=identity,
        dependencies={d.name: d.version for d in distributions()},
        platform=platform.platform() + " Python " + platform.python_version(),
        seeds=dict(master=c.seed, **seeds(c.seed)),
        row_counts=counts,
        elapsed_seconds=time.monotonic() - started,
    )


def unavailable(status: str, reason: str) -> dict:
    return dict(
        status=status,
        method="binary_box_msm",
        scope="binary synthetic only",
        bounds=[],
        tipping={"status": status, "lambda": None, "direction": "unavailable", "bracket": None},
        limitations=[reason],
    )


def estimand(c: Config, cohort: dict, t: str, r: str) -> dict:
    return dict(
        metric="policy_uplift",
        reward_unit="reward_probability",
        target_policy_id=t,
        reference_kind=c.estimation.reference_kind,
        reference_policy_id=r,
        population=cohort["population"],
        time_window=cohort["time_semantics"],
        description=f"Immediate reward under {t} minus {r} on the same source population.",
    )


def publish(out: Path, c: Config, **record) -> dict:
    from .reporting import render

    save(out / "config.resolved.json", c.model_dump())
    prov = record["provenance"]
    record.update(
        schema_version="1.0", run_id=digest([prov, record["estimand"]])[:16], artifacts=[]
    )
    record = json.loads(json.dumps(record, allow_nan=False, default=lambda v: v.item()))
    render(record, out)
    for f in sorted([*out.glob("*.*"), *out.glob("figures/*.png")]):
        if f.is_file() and f.name != "run.json":
            record["artifacts"].append(
                dict(path=str(f.relative_to(out)), kind=f.suffix[1:], sha256=sha(f.read_bytes()))
            )
    jsonschema.validate(record, read(ROOT / "schemas/run-result.schema.json"))
    save(out / "run.json", record)
    return record


def binary(p: float) -> np.ndarray:
    return np.array([1 - p, p])


def synthetic_meta(c: Config) -> dict:
    s = c.simulation
    return dict(
        schema_version="1.0",
        kind="synthetic",
        n_rows=s.n_before,
        n_actions=2,
        context_columns=["x_segment"],
        action_map=[dict(index=i, source_id=f"A{i}") for i in range(2)],
        position_map={},
        pscore_source="nominal_observed" if s.hidden_assignment_strength else "known_logged",
        source_files=[],
        cohort=dict(
            population=f"Before population ({s.p_heavy_before:.1%} heavy)",
            time_start=None,
            time_end=None,
            time_semantics="Before intervention",
            position=None,
            campaign=None,
        ),
        support_assessment="verified",
        support_reason="Positive logger for both actions in every finite state.",
        transform_history=["Independent Bernoulli draws"],
        notes=[
            f"Logger base P(A1)={s.logger_action1_probability}, overlap={s.overlap_strength}, hidden assignment={s.hidden_assignment_strength}"
        ],
    )


def evaluate(c: Config, source: Path, out: Path, overwrite: bool = False) -> dict:
    started = time.monotonic()
    destination(out, overwrite)
    manifest = read(source / "manifest.json")
    if manifest["config_sha256"] != digest(c.model_dump()):
        raise ValueError("Generation configuration mismatch")

    def checked(name):
        f = source / name
        if sha(f.read_bytes()) != manifest["files"][name]:
            raise ValueError("Input checksum mismatch: " + name)
        return f

    s = c.simulation
    meta = synthetic_meta(c)
    cohort = meta["cohort"]
    t, r = s.target_action1_probability, s.reference_action1_probability
    question = estimand(c, cohort, f"P(A1)={t}", f"P(A1)={r}")
    df = pd.read_parquet(checked("logged_before.parquet"))
    meta["source_files"] = [
        dict(
            path="logged_before.parquet",
            sha256=manifest["files"]["logged_before.parquet"],
            bytes=(source / "logged_before.parquet").stat().st_size,
        )
    ]
    jsonschema.validate(meta, read(ROOT / "schemas/feedback-metadata.schema.json"))
    save(out / "feedback.json", meta)
    results, diagnostics, decision, table, folds = infer(df, binary(t), binary(r), c, meta)
    table.to_parquet(out / "scores.parquet", index=False)
    save(out / "fold_manifest.json", folds)
    sensitivity = unavailable("not_run", "Sensitivity disabled")
    if c.sensitivity.enabled:
        from .sensitivity import analyze, calibrate, path

        rows = path(df, t, r, c.sensitivity.lambda_grid)
        sensitivity = analyze(rows)
        save(out / "sensitivity_values.json", rows)
    # Only the evaluator may read these files.
    truth = read(checked("oracle/expected_values.json"))
    if c.sensitivity.enabled:
        hidden = pd.read_parquet(checked("oracle/latent_diagnostics.parquet"))
        if not hidden.row_id.equals(df.row_id):
            raise ValueError("Unaligned hidden rows")
        save(
            out / "calibration.json", calibrate(df, t, r, hidden.true_pscore, truth["lambda_true"])
        )
    after = pd.read_parquet(checked("observed_after.parquet"))
    matched = truth["decomposition"] is not None
    naive = dict(
        status="available" if matched else "unavailable",
        gap=after.reward.mean() - df.reward.mean() if matched else None,
        before_description="Before reference"
        if matched
        else "Before logger differs from reference",
        after_description="After target" if matched else "After target lacks matched baseline",
        decomposition=truth["decomposition"],
    )
    benchmark = dict(
        kind="synthetic_population_oracle",
        status="available",
        intervals=[],
        limitations=["Evaluation only"],
        cohort_description=cohort["population"]
        + (
            f". Expected after-minus-before gap {100 * truth['naive_gap']:+.2f} pp."
            if matched
            else ""
        ),
        **{k: truth[k] for k in ["target_value", "reference_value", "uplift"]},
    )
    dataset = dict(
        kind="synthetic",
        name=c.name,
        source_status="completed",
        cohort=cohort,
        n_actions=2,
        action_map_sha256=digest(meta["action_map"]),
        pscore_source=meta["pscore_source"],
        notes=meta["notes"],
    )
    return publish(
        out,
        c,
        status="completed",
        provenance=provenance(
            c, digest(manifest["files"]), dict(before=len(df), after=len(after)), started
        ),
        dataset=dataset,
        estimand=question,
        estimates=results,
        diagnostics=diagnostics,
        benchmark=benchmark,
        naive=naive,
        sensitivity=sensitivity,
        verdict=decision,
        errors=[],
    )


def run(config: Config, output: Path, overwrite: bool = False) -> dict:
    c = Config.model_validate(config.model_dump())
    destination(output, overwrite)
    simulate(c, output / "data", overwrite)
    return evaluate(c, output / "data", output, True)

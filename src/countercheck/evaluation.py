"""Restartable, fixed-grid evaluation. Keep every attempt, including failures."""

import resource
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits

from .config import Config, load
from .experiments import binary, code_hash, provenance, synthetic_meta
from .inference import infer
from .storage import destination, digest, now, read, save, sha
from .synthetic import generate, seeds


def replication(c: Config) -> dict:
    from .sensitivity import calibrate

    start = time.monotonic()
    s = c.simulation
    df, after, o, hidden = generate(c)
    t, r = s.target_action1_probability, s.reference_action1_probability
    results, d, v, table, folds = infer(df, binary(t), binary(r), c, synthetic_meta(c))
    if c.name == "reward_misspecification":
        full = c.model_copy(deep=True)
        full.model.feature_set = "context_and_action"
        alternative = infer(df, binary(t), binary(r), full, synthetic_meta(full))[0]
        for item in alternative:
            if item["method"] in ("dm", "dr"):
                item["method"] += "_full"
                results.append(item)
    # Begin evaluator-only joins.
    if o["naive_gap"] is not None:
        results.append(
            dict(method="naive", intervals=[], uplift=float(after.reward.mean() - df.reward.mean()))
        )
    if s.hidden_assignment_strength:
        # True adjudication weights only for this separately labelled diagnostic.
        diff = (table.target_prob_factual - table.reference_prob_factual) / hidden.true_pscore
        diagnostic = table.q_target - table.q_reference + diff * (table.reward - table.q_factual)
        results.append(
            dict(method="dr_oracle_diagnostic", intervals=[], uplift=float(diagnostic.mean()))
        )
    msm = (
        calibrate(df, t, r, hidden.true_pscore.to_numpy(), o["lambda_true"])
        if c.sensitivity.enabled
        else {}
    )
    truth = {key: o[key] for key in ["target_value", "reference_value", "uplift"]}
    return dict(
        scenario=c.name,
        seed=c.seed,
        seeds=seeds(c.seed),
        config=digest(c.model_dump()),
        data=sha(pd.util.hash_pandas_object(df).values.tobytes()),
        truth=truth,
        decomposition=o["decomposition"],
        results=results,
        msm=msm,
        verdict=v,
        diagnostics=d,
        folds=folds,
        seconds=time.monotonic() - start,
    )


def observations(records: list) -> pd.DataFrame:
    rows = []
    for run in records:
        for result in run["results"]:
            for quantity, truth in run["truth"].items():
                if quantity not in result:
                    continue
                value = result[quantity]
                ci = next((x for x in result["intervals"] if x["target_quantity"] == quantity), {})
                lo, hi = ci.get("lower"), ci.get("upper")
                error = value - truth if value is not None else None
                w = run["diagnostics"]["target_weights"]
                rows.append(
                    dict(
                        scenario=run["scenario"],
                        seed=run["seed"],
                        method=result["method"],
                        quantity=quantity,
                        truth=truth,
                        value=value,
                        error=error,
                        relative_abs=abs(error / truth)
                        if abs(truth) >= 0.001 and error is not None
                        else None,
                        lower=lo,
                        upper=hi,
                        width=hi - lo if lo is not None else None,
                        covered=int(lo <= truth <= hi) if lo is not None else None,
                        verdict=run["verdict"]["status"],
                        ess=w["ess"],
                        maximum=w["max_weight"],
                        clicks=run["diagnostics"]["n_positive_rewards"],
                        seconds=run["seconds"],
                    )
                )
    return pd.DataFrame(rows)


def summarize(frame: pd.DataFrame, attempts: int) -> list:
    metrics = []
    for (scenario, m, q), g in frame.groupby(["scenario", "method", "quantity"]):
        e = g.error.dropna().astype(float)
        n = int(g.covered.count())
        hits = int(g.covered.sum())
        ci = binomtest(hits, n).proportion_ci(method="wilson") if n else None
        metrics.append(
            dict(
                scenario=scenario,
                method=m,
                quantity=q,
                attempted=attempts,
                valid=len(e),
                invalid_fraction=1 - len(e) / attempts,
                bias=e.mean(),
                variance=e.var(),
                rmse=np.sqrt((e**2).mean()),
                mae=e.abs().mean(),
                median_ae=e.abs().median(),
                mean_relative_abs=g.relative_abs.mean(),
                width=g.width.mean(),
                covered=hits,
                valid_intervals=n,
                missing_intervals=attempts - n,
                coverage=hits / n if n else None,
                wilson_low=ci.low if n else None,
                wilson_high=ci.high if n else None,
                abstentions=int(g.verdict.isin(["no_verdict", "inconclusive"]).sum()),
                mean_ess=g.ess.mean(),
                mean_max_weight=g.maximum.mean(),
                mean_clicks=g.clicks.mean(),
            )
        )
    return metrics


def study(c: Config, out: Path, overwrite: bool = False) -> int:
    from matplotlib.figure import Figure

    start = time.monotonic()
    b = c.benchmark
    if not b:
        raise ValueError("Synthetic benchmark required")
    cases = [load(f) for f in b.scenario_files]
    if any(not x.simulation for x in cases) or len({x.name for x in cases}) != len(cases):
        raise ValueError("Require distinct synthetic scenarios")
    spec = dict(config=c.model_dump(), cases=[x.model_dump() for x in cases], code=code_hash())
    manifest = out / "study.json"
    if manifest.exists() and not overwrite:
        if read(manifest) != spec:
            raise ValueError("Study settings changed. Choose a fresh output directory.")
    else:
        destination(out, overwrite)
        save(manifest, spec)
    work = out / "attempts" / digest(spec)
    work.mkdir(exist_ok=True, parents=True)
    records, failures = [], []
    with threadpool_limits(limits=1):
        for j, case in enumerate(cases):
            for seed in b.seeds:
                case.seed = seed
                path = work / f"{j}-{seed}.json"
                if not path.exists() or overwrite:
                    try:
                        result = replication(case)
                    except Exception as exc:
                        result = dict(
                            scenario=case.name, seed=seed, error=f"{type(exc).__name__}: {exc}"
                        )
                    temp = path.with_suffix(".tmp")
                    save(temp, result)
                    temp.replace(path)
                result = read(path)
                (failures if "error" in result else records).append(result)
            print(case.name, len(records), "completed,", len(failures), "failed", flush=True)
    save(out / "failures.json", failures)
    if not records:
        raise RuntimeError(str(failures[:1]))
    frame = observations(records)
    frame.to_csv(out / "runs.csv", index=False)
    metrics = pd.DataFrame(summarize(frame, len(b.seeds)))
    metrics.to_csv(out / "metrics.csv", index=False)
    checks = []
    for run in records:
        dr = next(x for x in run["results"] if x["method"] == "dr")
        bound = dr["parameters"]["formal_bound"]["lower"]
        msm = run["msm"]
        checks.append(
            dict(
                scenario=run["scenario"],
                seed=run["seed"],
                bound=bound,
                bound_failure=None if bound is None else bound > run["truth"]["target_value"],
                population_inside=None
                if not msm
                else msm["lower_uplift"] <= run["truth"]["uplift"] <= msm["upper_uplift"],
                **msm,
            )
        )
    pd.DataFrame(checks).to_csv(out / "checks.csv", index=False)
    fig = Figure(figsize=(9, 5), layout="constrained")
    ax = fig.subplots()
    for m in ["dr", "ipw", "snipw", "switch_dr", "dm"]:
        g = metrics[(metrics.quantity == "uplift") & (metrics.method == m)]
        if g.empty:
            continue
        ax.errorbar(
            g.scenario,
            g.coverage,
            yerr=np.maximum(0, [g.coverage - g.wilson_low, g.wilson_high - g.coverage]),
            fmt="o",
            label=m,
        )
    ax.tick_params(axis="x", labelrotation=24)
    ax.axhline(c.inference.confidence_level, ls="--", color="gray")
    ax.set(
        ylabel="Paired uplift coverage • Wilson 95% limits",
        title=f"{b.purpose} • {len(b.seeds)} seeds per scenario • {len(failures)} failed runs",
    )
    ax.legend(ncols=5)
    (out / "figures").mkdir(exist_ok=True)
    fig.savefig(out / "figures/coverage.png")
    import json

    save(
        out / "summary.json",
        dict(
            finished=now(),
            purpose=b.purpose,
            completed=len(records),
            failed=len(failures),
            peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            provenance=provenance(
                c, digest(spec), dict(attempts=len(records) + len(failures)), start
            ),
            metrics=json.loads(metrics.to_json(orient="records", double_precision=15)),
        ),
    )
    return len(failures)

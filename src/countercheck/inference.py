"""Paired bootstrap using sufficient statistics on shared rows or blocks."""

import numpy as np
import pandas as pd

from .config import Config
from .crossfit import cross_fit
from .estimators import estimates, scores
from .synthetic import seeds


def lower_bound(ipw: np.ndarray, cap: float, delta: float) -> float:
    x = np.asarray(ipw, float)
    n = len(x)
    if (
        x.ndim != 1
        or n < 2
        or not np.isfinite(x).all()
        or x.min() < 0
        or not np.isfinite(cap)
        or cap <= 0
        or not 0 < delta < 1
    ):
        raise ValueError("Invalid truncated IPW assumptions")
    y = np.minimum(x, cap)
    log = np.log(2 / delta)
    return float(
        max(0, y.mean() - np.sqrt(2 * y.var(ddof=1) * log / n) - 7 * cap * log / (3 * (n - 1)))
    )


def weights(w) -> dict:
    w = np.asarray(w, float)
    total = w.sum()
    ess = float(total**2 / (w @ w)) if total else None
    return dict(
        ess=ess,
        ess_ratio=ess / len(w) if total else None,
        max_weight=float(w.max()),
        max_weight_share=float(w.max() / total) if total else None,
        sum_weight=float(total),
        mean_weight=float(w.mean()),
        n_nonzero_weights=int(np.count_nonzero(w)),
        quantiles={str(p): float(np.quantile(w, p)) for p in [0.25, 0.5, 0.9, 0.95, 0.99, 0.999]},
        reason=None if total else "No positive weight",
    )


def paired(
    z: pd.DataFrame, rng: np.random.Generator, count: int, blocks=None, minimum: int = 2
) -> dict:
    # Multinomial group counts are exactly equivalent in law to drawing rows.
    # Compress identical synthetic scores, retaining empirical multiplicities.
    if blocks is None:
        frame = z.groupby(list(z.columns), sort=False).size()
        values = frame.index.to_frame(index=False).to_numpy(float)
        probabilities = frame.to_numpy() / len(z)
        sizes = np.ones(len(values))
        n = len(z)
    else:
        groups = z.groupby(np.asarray(blocks))
        n = len(groups)
        if n < minimum:
            return {}
        values = groups.sum().to_numpy()
        sizes = groups.size().to_numpy()
        probabilities = np.full(n, 1 / n)
    batches = []
    for start in range(0, count, 32):
        draws = rng.multinomial(n, probabilities, size=min(32, count - start))
        batches.append((draws @ values) / (draws @ sizes)[:, None])
    return dict(zip(z.columns, np.vstack(batches).T, strict=True))


def interval(v, quantity: str, c: Config) -> dict:
    i = c.inference
    vals = np.asarray([] if v is None else v, float)
    valid = vals[np.isfinite(vals)]
    ok = len(valid) >= i.minimum_valid_fraction * i.bootstrap_replicates
    tail = (1 - i.confidence_level) / 2
    lo, hi = np.quantile(valid, [tail, 1 - tail], method=i.quantile_method) if ok else (None, None)
    limits = [
        "Approximate paired percentiles, predictions and policies held fixed."
        if i.nuisance_mode == "fixed_nuisance"
        else "Paired resampling with grouped duplicate refits and frozen policies."
    ]
    if not ok:
        limits.append("Unavailable quantity, insufficient blocks or insufficient valid draws.")
    if ok and lo == hi:
        limits.append("Degenerate percentile interval.")
    if c.obd:
        limits.append("Time blocks approximate dependence. Reconstruction uncertainty excluded.")
    return dict(
        status="available" if ok else "unavailable",
        kind="percentile",
        target_quantity=quantity,
        confidence_level=i.confidence_level,
        lower=lo,
        upper=hi,
        resampling_unit=i.resampling_unit,
        n_replicates=i.bootstrap_replicates,
        n_valid_replicates=len(valid),
        nuisance_mode=i.nuisance_mode,
        conditional_on_policy_artifact=bool(c.obd),
        limitations=limits,
    )


def verdict(est: list, warnings: list) -> dict:
    primary = next((x for x in est if x["method"] == "dr"), None)
    ci = primary["intervals"][2] if primary else None
    direction = "unavailable"
    if ci and ci["status"] == "available":
        direction = (
            "positive" if ci["lower"] > 0 else "negative" if ci["upper"] < 0 else "overlaps_zero"
        )
    label = {"positive": "improved", "negative": "harmed"}.get(direction, "inconclusive")
    if warnings or not primary:
        label = "no_verdict"
    return dict(
        primary_estimator="dr",
        interval_direction=direction,
        status=label,
        reasons=warnings or [f"Paired DR interval direction is {direction}."],
        assumptions=[
            "Frozen policies, consistent rewards, support and no unmeasured confounding.",
            "Representative observations and appropriate resampling units.",
        ],
    )


def infer(
    df: pd.DataFrame,
    target: np.ndarray,
    reference: np.ndarray | None,
    c: Config,
    meta: dict,
    blocks=None,
) -> tuple:
    tau = c.estimation.switch_tau
    s = c.simulation
    uniform = bool(
        s
        and s.logger_action1_probability == 0.5
        and not s.overlap_strength
        and not s.hidden_assignment_strength
    )
    det = (target.max() == 1, reference is not None and reference.max() == 1)
    table, folds = cross_fit(df, target, reference, c)
    z = scores(table, tau, uniform, det)
    means = z.mean().to_dict()
    rng = np.random.default_rng(seeds(c.seed)["bootstrap"])
    i = c.inference
    if i.nuisance_mode == "fixed_nuisance":
        draws = paired(z, rng, i.bootstrap_replicates, blocks, i.minimum_blocks)
    else:
        samples = []
        for _ in range(i.bootstrap_replicates):
            sample = df.iloc[rng.integers(len(df), size=len(df))].reset_index(drop=True)
            sample["group"] = sample.row_id
            sample["row_id"] = sample.index.astype(str)
            if sample.group.nunique() < c.model.n_splits:
                samples.append({k: np.nan for k in means})
                continue
            fitted, _ = cross_fit(sample, target, reference, c)
            samples.append(scores(fitted, tau, uniform, det).mean().to_dict())
        draws = pd.DataFrame(samples).to_dict("list")
        draws = {k: np.asarray(v) for k, v in draws.items()}
    d = c.diagnostics
    warnings = list(meta.get("warnings", []))
    if meta["support_assessment"] != "verified":
        warnings.append(meta["support_reason"])
    if s and s.hidden_assignment_strength and s.hidden_outcome_strength:
        warnings.append("Injected confounding violates ignorability.")
    if df.reward.sum() < d.min_positive_rewards:
        warnings.append("Too few clicks.")
    diagnostics = dict(
        n_rows=len(df),
        n_positive_rewards=int(df.reward.sum()),
        support_assessment=meta["support_assessment"],
        support_reason=meta["support_reason"],
        thresholds=d.model_dump(),
        warnings=warnings,
    )
    for name in ["target", "reference"]:
        w = weights(table[name + "_weight"]) if name + "_weight" in table else None
        diagnostics[name + "_weights"] = w
        if w and (
            not w["ess"]
            or w["ess"] < d.min_ess
            or w["ess_ratio"] < d.min_ess_ratio
            or w["max_weight_share"] > d.max_weight_share
        ):
            warnings.append(name + " weights fail ESS or concentration threshold.")
    bound = i.formal_bound
    eligible = bool(
        bound.enabled
        and s
        and not s.hidden_assignment_strength
        and meta["support_assessment"] == "verified"
        and len(df) > 1
    )
    formal = dict(
        status="available" if eligible else "not_available",
        lower=lower_bound(z.target_ipw, bound.cap, bound.delta) if eligible else None,
        reason="Fixed target value only, independent binary rewards, known probabilities and prespecified cap."
        if eligible
        else "Disabled or IID known propensity conditions unmet.",
        cap=bound.cap,
        delta=bound.delta,
        method=bound.method,
    )
    results = []
    for m in c.estimation.methods:
        a, b, u = estimates(means, m)
        params = {}
        limitations = []
        if m == "dr":
            params = dict(
                formal_bound=formal,
                model=", ".join(sorted({f["model"] for f in folds})),
                folds=len(folds),
                action_counts={str(k): int(v) for k, v in df.action.value_counts().items()},
            )
        if m == "switch_dr":
            params = dict(tau=tau, switched_fraction=float((table.target_weight > tau).mean()))
            limitations.append("Suppressing large-weight corrections can introduce bias.")
        if m == "replay":
            for side in ["target", "reference"]:
                if side + "_accepted" in z:
                    params[side + "_accepted"] = int(z[side + "_accepted"].sum())
                    params[side + "_rate"] = means[side + "_accepted"]
            if u is None:
                limitations.append(
                    "Replay needs uniform random logging, deterministic policies and accepted rows for each reported quantity."
                )
        reason = None if a is not None else (limitations or ["No positive target weights"])[0]
        if m == "snipw" and b is None:
            limitations.append("Zero reference weight denominator.")
        ci = [
            interval(v, k, c)
            for v, k in zip(
                estimates(draws, m), ["target_value", "reference_value", "uplift"], strict=True
            )
        ]
        results.append(
            dict(
                method=m,
                status="available" if a is not None else "unavailable",
                target_value=a,
                reference_value=b,
                uplift=u,
                intervals=ci,
                parameters=params,
                limitations=limitations,
                reason=reason,
            )
        )
    decision = verdict(results, warnings.copy())
    if s and (
        s.hidden_assignment_strength
        or s.overlap_strength
        or s.logger_action1_probability != s.reference_action1_probability
    ):
        warnings.append(
            "Naive gap unavailable because the before logger differs from the fixed reference."
        )
    return results, diagnostics, decision, table.join(z.set_axis(table.index)), folds

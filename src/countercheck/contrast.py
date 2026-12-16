"""C02 v1. Point estimates of an immediate paired contrast, never decisions."""

import numpy as np
import pandas as pd

from .estimators import estimates, scores

METHODS = ("dm", "ipw", "snipw", "dr", "switch_dr", "sndr", "drps", "dros", "c02")


def shrink(d: np.ndarray, n: int) -> np.ndarray:
    """Su et al. optimistic map extended to a signed coefficient, lambda=n."""
    d = np.asarray(d, dtype=float)
    if n < 1 or not np.isfinite(d).all():
        raise ValueError("Invalid size or coefficient")
    return d / (1.0 + (d / np.sqrt(n)) ** 2)


def contrasts(table: pd.DataFrame, tau: float, *, observed: bool) -> dict[str, float]:
    """Consume only validated cross-fit outputs. An observed reference stays factual."""
    n = len(table)
    if not n or observed == ("reference_weight" in table):
        raise ValueError("Missing data or incorrect reference mode")

    def vector(key):
        a = table[key].to_numpy(float)
        if not np.isfinite(a).all():
            raise ValueError(key)
        if key.endswith("_weight"):
            if a.min() < 0 or a.sum() <= 0:
                raise ValueError("Invalid or zero weight mass")
        elif a.min() < 0 or a.max() > 1:
            raise ValueError("Invalid probability or reward")
        return a

    y = vector("reward")
    f = vector("q_factual")
    e = y - f
    target = vector("target_weight")
    ref = np.ones(n) if observed else vector("reference_weight")
    base = vector("q_target") - (f if observed else vector("q_reference"))
    means = scores(table, tau).mean().to_dict()
    values = {m: estimates(means, m)[2] for m in METHODS[:5]}
    # For the observed logger, f + 1*(y-f) = y exactly.
    for m, func in (
        ("sndr", lambda w: w / w.mean()),
        ("drps", lambda w: np.minimum(w, np.sqrt(n))),
        ("dros", lambda w: shrink(w, n)),
    ):
        values[m] = np.mean(base + (func(target) - (ref if observed else func(ref))) * e)
    values["c02"] = np.mean(base + shrink(target - ref, n) * e)
    if not np.isfinite(list(values.values())).all():
        raise ValueError("Non-finite estimate")
    return {m: float(x) for m, x in values.items()}

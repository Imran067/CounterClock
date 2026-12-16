"""Observed data only. Policy arrays share the canonical action order."""

import numpy as np
import pandas as pd


def validate(df: pd.DataFrame, k: int) -> None:
    if len(df) == 0 or k < 2 or df.row_id.isna().any() or not df.row_id.is_unique:
        raise ValueError("Empty feedback or invalid identities")
    if not pd.api.types.is_integer_dtype(df.action) or not df.action.between(0, k - 1).all():
        raise ValueError("Invalid action")
    if (
        not np.isfinite(df[["reward", "pscore"]].to_numpy(float)).all()
        or not df.reward.between(0, 1).all()
        or not df.pscore.between(0, 1, inclusive="right").all()
    ):
        raise ValueError("Invalid reward or factual propensity")


def policy(p, n: int, k: int, tolerance: float = 1e-8) -> np.ndarray:
    p = np.asarray(p, float)
    if p.shape == (k,):
        p = np.broadcast_to(p, (n, k))
    if (
        p.shape != (n, k)
        or not np.isfinite(p).all()
        or p.min() < 0
        or p.max() > 1
        or np.any(abs(p.sum(1) - 1) > tolerance)
    ):
        raise ValueError("Invalid policy probabilities")
    return p


def check_support(logger: np.ndarray, target: np.ndarray) -> None:
    if logger.shape != target.shape or ((logger == 0) & (target > 0)).any():
        raise ValueError("Unsupported target action")


def reduce_predictions(
    df: pd.DataFrame, q: np.ndarray, target, reference=None, tolerance=1e-8
) -> pd.DataFrame:
    n, k = q.shape
    validate(df, k)
    if n != len(df) or not np.isfinite(q).all() or q.min() < 0 or q.max() > 1:
        raise ValueError("Invalid predictions")
    rows = (np.arange(n), df.action.to_numpy())
    data = df[["row_id", "action", "reward", "pscore"]].copy()
    data["q_factual"] = q[rows]
    for name, pi in [("target", target), ("reference", reference)]:
        if pi is None:
            continue
        p = policy(pi, n, k, tolerance)
        data[name + "_prob_factual"] = p[rows]
        data[name + "_weight"] = p[rows] / df.pscore.to_numpy(float)
        data["q_" + name] = np.einsum("ij,ij->i", p, q)
    return data


def scores(
    table: pd.DataFrame,
    tau: float,
    uniform: bool = False,
    deterministic: tuple[bool, bool] = (False, False),
) -> pd.DataFrame:
    if tau < 0 or np.isnan(tau):
        raise ValueError("Invalid Switch threshold")
    r = table.reward.to_numpy(float)
    out = {}
    for i, name in enumerate(["target", "reference"]):
        prefix = name + "_"
        if prefix + "weight" not in table:
            if i == 0:
                raise ValueError("Missing target")
            for method in ["dm", "ipw", "dr", "switch_dr", "snipw"]:
                out[prefix + method] = r
            out[prefix + "den"] = np.ones(len(r))
            continue
        w = table[prefix + "weight"].to_numpy(float)
        q = table["q_" + name].to_numpy(float)
        correction = w * (r - table.q_factual.to_numpy(float))
        out[prefix + "dm"] = q
        out[prefix + "ipw"] = out[prefix + "snipw"] = w * r
        out[prefix + "dr"] = q + correction
        out[prefix + "switch_dr"] = q + np.where(w <= tau, correction, 0.0)
        out[prefix + "den"] = w
        if uniform and deterministic[i]:
            out[prefix + "accepted"] = np.asarray(w > 0, float)
            out[prefix + "replay"] = r * (w > 0)
    result = pd.DataFrame(out)
    if not np.isfinite(result.values).all():
        raise ValueError("Nonfinite scores")
    return result


def estimates(means: dict, method: str) -> tuple:
    """Works on scalar means and vectors of bootstrap means."""

    def value(prefix):
        num = means.get(prefix + method)
        if num is None:
            return None
        if method not in ("snipw", "replay"):
            return num
        den = means[prefix + ("den" if method == "snipw" else "accepted")]
        if np.ndim(den) == 0:
            return num / den if den else None
        return np.divide(num, den, out=np.full_like(num, np.nan), where=den > 0)

    t, r = value("target_"), value("reference_")
    return t, r, None if t is None or r is None else t - r

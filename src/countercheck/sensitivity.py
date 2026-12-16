"""Binary globally normalized empirical odds boxes, separate from sampling error."""

import numpy as np
import pandas as pd

from .estimators import validate


def box(p: np.ndarray, level: float) -> tuple:
    if not np.isfinite(level) or level < 1 or not ((p > 0) & (p <= 1)).all():
        raise ValueError("Invalid sensitivity box")
    odds = 1 / p - 1
    return 1 + odds / level, 1 + odds * level


def extrema(c: np.ndarray, p: np.ndarray, level: float) -> tuple[float, float]:
    c = np.asarray(c, float)
    p = np.asarray(p, float)
    if c.ndim != 1 or len(c) == 0 or c.shape != p.shape or not np.isfinite(c).all():
        raise ValueError("Invalid objective")
    lo, hi = box(p, level)
    if level == 1:
        mean = float(lo @ c / lo.sum())
        return mean, mean
    order = np.argsort(c, kind="stable")

    def splits(left, right):
        return np.r_[0.0, np.cumsum(left[order])] + np.r_[np.cumsum(right[order][::-1])[::-1], 0.0]

    # A maximizing corner places upper weights above its ratio. Reverse for minimum.
    lower = splits(hi * c, lo * c) / splits(hi, lo)
    upper = splits(lo * c, hi * c) / splits(lo, hi)
    return float(lower.min()), float(upper.max())


def objectives(df: pd.DataFrame, t: float, r: float) -> dict:
    validate(df, 2)
    if not 0 <= t <= 1 or not 0 <= r <= 1:
        raise ValueError("Invalid policy")
    a = df.action.to_numpy(int)
    y = 2 * df.reward.to_numpy(float)
    return dict(
        target=y * np.where(a, t, 1 - t),
        reference=y * np.where(a, r, 1 - r),
        uplift=y * (t - r) * (2 * a - 1),
    )


def path(df, t, r, grid) -> list:
    if not grid or grid[0] != 1 or list(grid) != sorted(set(grid)):
        raise ValueError("Invalid grid")
    values = objectives(df, t, r)
    rows = []
    for level in grid:
        row = {"lambda": level}
        for k, c in values.items():
            row["lower_" + k], row["upper_" + k] = extrema(c, df.pscore.to_numpy(float), level)
        rows.append(row)
    return rows


def analyze(rows: list) -> dict:
    nominal = rows[0]["lower_uplift"]
    direction = "improvement" if nominal > 0 else "harm" if nominal < 0 else "unavailable"
    tipping = {"status": "beyond_grid", "lambda": None, "direction": direction, "bracket": None}
    if nominal == 0:
        tipping.update({"status": "nominal_not_established", "lambda": 1.0})
    else:
        for prev, row in zip(rows[:-1], rows[1:], strict=True):
            if row["lower_uplift"] <= 0 <= row["upper_uplift"]:
                tipping.update(
                    {
                        "status": "crossed",
                        "lambda": row["lambda"],
                        "bracket": [prev["lambda"], row["lambda"]],
                    }
                )
                break
    return dict(
        status="completed",
        method="binary_box_msm",
        scope="Binary synthetic, globally normalized shared inverse weights",
        bounds=[
            {k: v for k, v in row.items() if k in ("lambda", "lower_uplift", "upper_uplift")}
            for row in rows
        ],
        tipping=tipping,
        limitations=[
            "Empirical odds box, no sampling adjustment. Lambda 1 uses global normalization and can differ from DR."
        ],
    )


def calibrate(df, t, r, true_pscore, level) -> dict:
    lo, hi = box(df.pscore.to_numpy(float), level)
    w = 1 / np.asarray(true_pscore, float)
    if w.shape != lo.shape:
        raise ValueError("Misaligned diagnostic")
    contained = bool(np.all((lo - 1e-9 <= w) & (w <= hi + 1e-9)))
    result = dict(lambda_true=level, weights_contained=contained, objectives_contained=True)
    for key, c in objectives(df, t, r).items():
        a, b = extrema(c, df.pscore.to_numpy(float), level)
        actual = float(w @ c / w.sum())
        result["lower_" + key], result["upper_" + key], result["oracle_" + key] = a, b, actual
        result["objectives_contained"] &= a - 1e-10 <= actual <= b + 1e-10
    if not contained or not result["objectives_contained"]:
        raise ValueError("Injected mechanism outside calibrated box")
    return result

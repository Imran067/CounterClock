"""Read-only inputs for the browser. No fitting or oracle access by the views."""

from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .contrast import shrink
from .synthetic import generate


def preview(cfg: Config) -> tuple[float, float]:
    """Sample just as the experiment does. Only observed click averages leave here."""
    before, after, _, _ = generate(cfg)
    return float(before.reward.mean()), float(after.reward.mean())


def rates(record: dict) -> tuple[float, float] | None:
    gap = record["naive"]["gap"]
    checks = record["diagnostics"]
    if gap is None or not checks["n_rows"] or record["dataset"]["kind"] != "synthetic":
        return None
    before = checks["n_positive_rewards"] / checks["n_rows"]
    return before, before + gap


def weight_counts(directory: Path, record: dict) -> list[dict]:
    """Histogram only on matched synthetic score files, never ship rows to the browser."""
    if record["dataset"]["kind"] != "synthetic" or not (directory / "scores.parquet").exists():
        return []
    col = pd.read_parquet(directory / "scores.parquet", columns=["target_weight"])["target_weight"]
    w = record["diagnostics"]["target_weights"]
    if (
        len(col) != record["diagnostics"]["n_rows"]
        or not np.isclose(col.sum(), w["sum_weight"])
        or not np.isclose(col.max(), w["max_weight"])
    ):
        return []
    edges = [0, 0.5, 1, 2, 5, 10, 100, np.inf]
    bins = np.histogram(col, bins=edges)[0]
    return [
        {"Weight": label, "Rows": int(n)}
        for label, n in zip(
            ["<0.5", "0.5–<1", "1–<2", "2–<5", "5–<10", "10–<100", "≥100"], bins, strict=True
        )
    ]


def shrinkage_series(n: int) -> list[dict]:
    x = np.arange(-400, 401, 10, dtype=float)
    return [
        {"Difference": d, "Coefficient": float(y), "Method": label}
        for label, ys in (("DR", x), ("CAS", shrink(x, n)))
        for d, y in zip(x.tolist(), ys, strict=True)
    ]

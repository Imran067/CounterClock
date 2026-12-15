"""Checks for the nuisance-model ablation independent of final study outcomes."""

from pathlib import Path
from runpy import run_path

import numpy as np
import pytest

study = run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "c02_models.py"))
settings, summarize, trial = (study[name] for name in ("settings", "summarize", "trial"))


def test_paired_errors_and_failure_denominator():
    rows = [dict(point={"logistic_c02": x, "lightgbm_c02": -x}, truth=0.0) for x in (0.03, -0.04)]
    result = summarize([*rows, {"error": "missing fit"}], 1)
    assert (result["attempts"], result["completed"], result["failures"]) == (3, 2, 1)
    m = result["methods"]["lightgbm_c02"]
    assert m["rmse_pp"] == pytest.approx(np.sqrt(12.5))
    assert m["bias_pp"] == pytest.approx(0.5)
    assert m["mae_pp"] == pytest.approx(3.5)
    assert m["paired95_pp"] == [0.0, 0.0]


def test_reversal_and_same_logs():
    pytest.importorskip("lightgbm")
    first = trial("weak", 91)
    second = trial("reversed", 91)
    assert first["truth"] == pytest.approx(-0.0072)
    assert second["truth"] == pytest.approx(0.0072)
    assert settings("moderate", 91, "logistic").simulation.overlap_strength == 4
    for row in (first, second):
        assert len(row["point"]) == 18
        for method in ("ipw", "snipw"):
            assert row["point"]["lightgbm_" + method] == row["point"]["logistic_" + method]

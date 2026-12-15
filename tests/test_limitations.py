"""Independent arithmetic, scope and chronology checks for follow-up studies."""

from pathlib import Path
from runpy import run_path

import numpy as np
import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
region = run_path(str(SCRIPTS / "confounding_check.py"))["region"]


def data():
    return pd.DataFrame(
        dict(
            row_id=range(4),
            action=[0, 0, 1, 1],
            reward=[0, 0, 1, 1],
            pscore=[0.75, 0.75, 0.25, 0.25],
        )
    )


def test_binary_region_exact_extremes_and_reversal():
    # Two successes out of two give lower limit sqrt(alpha/2) per arm.
    q = np.sqrt(0.025 / 2)
    frame = data()
    assert region(frame, 1, 0, 1) == pytest.approx([2 * q - 1, 1])
    assert region(frame, 1, 0, 2) == pytest.approx([(0.625 + 0.875) * q - 1, 1])
    assert region(frame, 0, 1, 2) == pytest.approx([-1, 1 - 1.5 * q])
    assert region(frame, 0.5, 0.5, 16) == [0, 0]
    assert region(frame.iloc[:2], 1, 0, 1) == pytest.approx([q - 1, 1])


@pytest.mark.parametrize("field,value", [("pscore", 0.85), ("pscore", 1.0), ("reward", 0.5)])
def test_reject_unsupported_feedback(field, value):
    frame = data().astype({"reward": float})
    frame.loc[0, field] = value
    with pytest.raises(ValueError):
        region(frame, 1, 0, 2)


def test_chronology_missing_minutes_and_normalization(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    methods = run_path(str(SCRIPTS / "bts_completion.py"))
    prior = np.array([0.5, 0.3, 0.2])
    minute = np.array([10, 10, 11, 11, 12, 14])
    action = np.array([0, 0, 0, 2, 2, 0])
    p = np.array([0.4, 0.2, 0.7, 0.5, 0.9, 0.8])
    counts, idx = methods["lagged"](minute, action, prior)
    complete, other = methods["complete"](minute, action, p, prior)
    np.testing.assert_array_equal(idx, other)
    np.testing.assert_allclose(counts[1], np.array([7, 3, 2]) / 12)
    np.testing.assert_allclose(complete[1], [0.3, 0.42, 0.28])
    np.testing.assert_allclose(complete[2], [7 / 12, 0, 5 / 12])
    for table in (counts, complete):
        np.testing.assert_allclose(table.sum(axis=1), 1)
        np.testing.assert_allclose(table[[0, -1]], [prior, prior])
    p[2:] = 0.01
    changed, _ = methods["complete"](minute, action, p, prior)
    np.testing.assert_allclose(complete[:2], changed[:2])
    with pytest.raises(ValueError):
        methods["lagged"](minute, action, prior / 2)

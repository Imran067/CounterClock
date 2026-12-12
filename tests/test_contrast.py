"""Independent C02 arithmetic, invariants and paired bootstrap checks."""

import numpy as np
import pandas as pd
import pytest

from countercheck.config import ROOT
from countercheck.contrast import METHODS, contrasts, shrink


@pytest.fixture
def table():
    # One reward at an action chosen with probability 1/8 by the reference.
    # Both fitted reward surfaces are identically zero.
    return pd.DataFrame(
        dict(
            reward=[1.0, 0, 0, 0],
            q_factual=0.0,
            q_target=0.0,
            q_reference=0.0,
            target_weight=[8.0, 0, 0, 0],
            reference_weight=1.0,
        )
    )


def test_frozen_pair(table):
    result = contrasts(table, 10, observed=False)
    assert result == pytest.approx(
        dict(
            dm=0,
            ipw=7 / 4,
            snipw=3 / 4,
            dr=7 / 4,
            switch_dr=7 / 4,
            sndr=3 / 4,
            drps=1 / 4,
            dros=(8 / 17 - 4 / 5) / 4,
            c02=7 / 53,
        )
    )
    reversed_table = table.assign(
        target_weight=table.reference_weight, reference_weight=table.target_weight
    )
    rev = contrasts(reversed_table, 10, observed=False)
    assert rev == pytest.approx({m: -x for m, x in result.items()})
    equal = table.assign(target_weight=table.reference_weight)
    assert set(contrasts(equal, 10, observed=False).values()) == {0.0}


def test_observed_reference(table):
    t = table.drop(columns=["reference_weight", "q_reference"])
    r = contrasts(t, 10, observed=True)
    assert r["dros"] == pytest.approx((8 / 17 - 1) / 4)
    assert r["c02"] == pytest.approx(7 / 53)
    # Changing all predictions by the same amount leaves b=0 but changes residuals.
    t["q_target"] = t["q_factual"] = 0.5
    assert contrasts(t, 10, observed=True)["c02"] == pytest.approx((14 / 53 + 3 * 0.4) / 4)
    with pytest.raises(ValueError):
        contrasts(t, 10, observed=False)


def test_shrink():
    d = np.array([-40.0, -10.0, 0, 10.0, 40.0])
    v = shrink(d, 100)
    np.testing.assert_allclose(v, [-40 / 17, -5, 0, 5, 40 / 17])
    np.testing.assert_allclose(shrink(d, 10**12), d, rtol=1e-7)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("target_weight", -1.0),
        ("reference_weight", 0.0),
        ("q_factual", np.nan),
        ("reward", 2.0),
        ("target_weight", np.inf),
    ],
)
def test_invalid(table, key, value):
    table[key] = value
    with pytest.raises(ValueError):
        contrasts(table, 10, observed=False)


def test_paired_constant_error_and_failures(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    from contrast_study import summarize

    rows = [
        dict(truth=0, point={m: (0.01 if m == "c02" else 0.02) * sign for m in METHODS})
        for sign in [-1, 1]
    ]
    stats = summarize([*rows, {"error": "fixture"}], 1)
    assert (stats["completed"], stats["failures"]) == (2, 1)
    assert stats["methods"]["dr"]["paired95_pp"] == pytest.approx([-1, -1])
    assert stats["methods"]["c02"]["bias_pp"] == 0
    assert summarize([{"error": "fixture"}], 1)["completed"] == 0

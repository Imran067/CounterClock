import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from countercheck.config import load
from countercheck.crossfit import cross_fit
from countercheck.estimators import check_support, estimates, reduce_predictions, scores
from countercheck.synthetic import generate

fixture = json.loads(Path("fixtures/hand_calculated_ope.json").read_text())
rows = pd.DataFrame(fixture["rows"]).rename(columns={"observed_propensity": "pscore"})
q = np.array(rows.q_hat.tolist())
t, r = rows.target_probability.tolist(), rows.reference_probability.tolist()


@pytest.mark.parametrize("obs", [False, True])
def test_fixture(obs):
    table = reduce_predictions(rows, q, t, None if obs else r)
    z = scores(table, 1)
    expected = fixture["expected"]
    for m in expected["target"]:
        a, b, d = estimates(z.mean().to_dict(), m)
        assert a == pytest.approx(expected["target"][m]["value"])
        assert b == pytest.approx(0.5 if obs else expected["reference"][m]["value"])
        assert d == pytest.approx(
            expected["observed_logger_uplift" if obs else "uplift"][m]["value"]
        )
    for name in ["target"] if obs else ["target", "reference"]:
        np.testing.assert_allclose(
            z[name + "_dr"], [v["value"] for v in expected[name + "_dr_scores"]]
        )
        np.testing.assert_allclose(
            table[name + "_weight"], [v["value"] for v in expected[name + "_weights"]]
        )
    for tau, method in [(0, "dm"), (np.inf, "dr")]:
        np.testing.assert_array_equal(scores(table, tau).target_switch_dr, z["target_" + method])


def test_dr_identity():
    # Equal mass over actions. Rewards have exact conditional means .25 and .75.
    df = pd.DataFrame(
        dict(row_id=range(8), action=[0] * 4 + [1] * 4, reward=[1, 0, 0, 0, 1, 1, 1, 0], pscore=0.5)
    )
    for p, pred in [(0.5, [0.7, 0.1]), (0.2, [0.25, 0.75])]:
        tab = reduce_predictions(df.assign(pscore=p), np.tile(pred, (8, 1)), [0.2, 0.8])
        assert scores(tab, 1).target_dr.mean() == pytest.approx(0.65)
    assert scores(tab, 1).target_ipw.mean() > 1


def test_invalid():
    for kw in [
        dict(pscore=0),
        dict(action=-1),
        dict(reward=2),
        dict(pscore=np.nan),
        dict(row_id="same"),
    ]:
        with pytest.raises(ValueError):
            reduce_predictions(rows.assign(**kw), q, t)
    for bad in [[0.1, 0.1], [1.1, -0.1], [np.inf, 0], [[0, 1]]]:
        with pytest.raises(ValueError):
            reduce_predictions(rows, q, bad)
    with pytest.raises(ValueError):
        check_support(np.array([1, 0]), np.array([0, 1]))
    tab = reduce_predictions(rows.assign(action=0), q, [0, 1])
    assert estimates(scores(tab, 1).mean().to_dict(), "snipw")[0] is None


def test_leakage_and_fallback():
    c = load("configs/smoke.yaml")
    df = generate(c)[0]
    df["group"] = df.index // 2

    def fit(d):
        return cross_fit(d, np.array([0.2, 0.8]), np.array([0.8, 0.2]), c)[0]

    a = fit(df)
    assert a.groupby(df.group).fold_id.nunique().max() == 1
    mask = a.fold_id == 0
    df.loc[mask, "reward"] = 1 - df.loc[mask, "reward"]
    np.testing.assert_array_equal(a.q_factual[mask], fit(df).q_factual[mask])
    assert np.allclose(fit(df.assign(reward=0)).q_factual, 1 / 1002)
    assert np.allclose(fit(df.assign(reward=1)).q_factual, 1001 / 1002)

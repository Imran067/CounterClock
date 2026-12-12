import numpy as np
import pandas as pd
import pytest

from countercheck.config import load
from countercheck.estimators import estimates
from countercheck.inference import infer, interval, lower_bound, paired, weights
from countercheck.synthetic import generate

meta = dict(support_assessment="verified", support_reason="enumerated")


def test_known():
    c = load("configs/smoke.yaml")
    c.inference.bootstrap_replicates = 3
    ci = interval(np.array([1, 2, 3]), "uplift", c)
    assert [ci["lower"], ci["upper"]] == pytest.approx([1.05, 2.95])
    assert interval(np.array([1, np.nan, 3]), "uplift", c)["lower"] is None
    assert (
        weights([1, 1, 1])["ess"] == 3
        and weights([0, 2])["ess"] == 1
        and weights([0, 0])["ess"] is None
    )
    assert lower_bound(np.ones(100), 1, 0.05) == pytest.approx(1 - 7 * np.log(40) / 297)
    assert lower_bound([0.0, 1.0], 2, 0.05) == 0
    for x, cap in [([1], 1), ([-1, 1], 2), ([1, 1], 0)]:
        with pytest.raises(ValueError):
            lower_bound(x, cap, 0.05)


def test_pairing():
    z = pd.DataFrame(
        dict(target_snipw=[1, 0], reference_snipw=[1, 0], target_den=[1, 2], reference_den=[1, 2])
    )
    a, b, u = estimates(paired(z, np.random.default_rng(10), 100), "snipw")
    assert set(a) == {0, 1 / 3, 1} and (a == b).all() and not u.any()
    assert paired(z, None, 100, [1, 1]) == {}


def test_refit():
    c = load("configs/smoke.yaml")
    c.inference.nuisance_mode = "refit_pipeline"
    c.inference.bootstrap_replicates = 4
    p = np.array([0.2, 0.8])
    e, d, v, *_ = infer(generate(c)[0], p, p, c, dict(meta, support_assessment="violated"))
    assert v["status"] == "no_verdict"
    for item in e[:-1]:
        ci = item["intervals"][2]
        assert ci["lower"] == ci["upper"] == 0


def test_replay():
    c = load("configs/replay.yaml")
    e, *_ = infer(generate(c)[0], np.array([0, 1]), np.array([0.5, 0.5]), c, meta)
    assert e[-1]["target_value"] > 0 and e[-1]["uplift"] is None

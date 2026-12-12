from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from countercheck.config import load
from countercheck.sensitivity import analyze, calibrate, extrema, path
from countercheck.storage import read
from countercheck.synthetic import generate


def test_fixture_bounds():
    f = read(Path("fixtures/sensitivity_expected.json"))
    df = pd.DataFrame(
        dict(
            action=f["action"],
            reward=f["reward"],
            pscore=f["nominal_observed_propensity"],
            row_id=range(4),
        )
    )
    rows = path(df, 0.8, 0.2, [1, 2, 4])
    for obs, item in zip(rows, f["grid"], strict=True):
        for key, name in [
            ("target", "target_value"),
            ("reference", "reference_value"),
            ("uplift", "shared_weight_uplift"),
        ]:
            for side in ["lower", "upper"]:
                assert obs[side + "_" + key] == pytest.approx(item["expected"][name][side]["value"])
    assert analyze(rows)["tipping"]["bracket"] == [2, 4]
    assert analyze(rows[:2])["tipping"]["status"] == "beyond_grid"
    assert analyze(path(df, 0.2, 0.8, [1, 4]))["tipping"]["direction"] == "harm"
    assert analyze(path(df, 0.2, 0.2, [1, 4]))["tipping"]["status"] == "nominal_not_established"


def test_corners():
    rng = np.random.default_rng(99)
    for n in [1, 4, 8, 12]:
        p = rng.uniform(0.001, 0.99, n)
        p[0] = 0.00001
        for c in [np.zeros(n), np.ones(n), rng.integers(-2, 3, n)]:
            last = (np.inf, -np.inf)
            for level in [1, 2, 8]:
                choices = np.array(list(product([level, 1 / level], repeat=n)))
                w = 1 + choices * (1 - p) / p
                values = w @ c / w.sum(1)
                a, b = extrema(c, p, level)
                assert (a, b) == pytest.approx((values.min(), values.max()))
                assert a <= last[0] + 1e-10 and b >= last[1] - 1e-10
                last = a, b


def test_injection():
    for name in ["simpson", "confounding"]:
        c = load("configs/" + name + ".yaml")
        for c.seed in range(100, 110):
            df, _, o, h = generate(c)
            result = calibrate(df, 0.8, 0.2, h.true_pscore, o["lambda_true"])
            assert result["weights_contained"] and result["objectives_contained"]
    c.simulation.logger_action1_probability = 0.5
    assert generate(c)[2]["lambda_true"] == pytest.approx(np.exp(2))

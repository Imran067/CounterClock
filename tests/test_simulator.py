from pathlib import Path

import pytest

from countercheck.config import load
from countercheck.storage import read
from countercheck.synthetic import generate


def test_simpson():
    c = load("configs/smoke.yaml")
    d, _, o, _ = generate(c)
    assert set(d) == {"row_id", "x_segment", "action", "reward", "pscore"}
    assert d.equals(generate(c)[0])
    c.seed += 1
    other, _, truth, _ = generate(c)
    assert not d.equals(other) and truth == o
    values = read(Path("fixtures/simpson_expected.json"))["expected"]
    delta = o["decomposition"]
    for key, v in zip(
        values,
        [
            o["reference_value"],
            o["target_value"],
            o["after_target_value"],
            o["uplift"],
            o["naive_gap"],
            delta["composition"],
            delta["drift"],
            100 * o["uplift"],
            100 * o["naive_gap"],
        ],
        strict=True,
    ):
        assert v == pytest.approx(values[key]["value"])
    for scenario in ["overlap", "confounding", "misspecified"]:
        assert generate(load(f"configs/{scenario}.yaml"))[2]["decomposition"] is None


def test_config():
    for f in Path("configs").glob("*.yaml"):
        load(f)
    c = load("configs/smoke.yaml")
    with pytest.raises(ValueError):
        type(c).model_validate(dict(c.model_dump(), typo=1))
    c.simulation.reward_scale = 100
    with pytest.raises(ValueError):
        type(c).model_validate(c.model_dump())

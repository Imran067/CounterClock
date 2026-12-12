import runpy

import pytest


def test_risk_denominators():
    study = runpy.run_path("scripts/ablation.py")
    r = dict(
        seed=1,
        scenario="toy",
        truth=dict(uplift=-0.1),
        diagnostics=dict(support_assessment="verified"),
        verdict=dict(status="no_verdict", interval_direction="positive"),
    )
    pair = study["compare"](r)
    s = study["summary"]([pair, dict(error="failed"), dict(base=-1, gated=-1, truth=-1)])
    assert s["base"]["conditional"] == 0.5
    assert s["prevented"]["rate"] == 1 / 3
    assert s["failed"] == 1 and s["gated"]["rate"] == 1 / 3
    assert study["summary"]([pair])["gated"]["conditional"] is None
    r["diagnostics"]["support_assessment"] = "violated"
    with pytest.raises(ValueError):
        study["compare"](r)

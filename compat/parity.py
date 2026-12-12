"""Verify the isolated OBP release on exactly the core's analytical inputs."""

import json
from pathlib import Path

import numpy as np
from obp.ope import (
    DirectMethod,
    DoublyRobust,
    InverseProbabilityWeighting,
    SelfNormalizedInverseProbabilityWeighting,
    SwitchDoublyRobust,
)


def check() -> None:
    fixture = json.loads(
        (Path(__file__).resolve().parents[1] / "fixtures/hand_calculated_ope.json").read_text()
    )

    def column(key: str) -> np.ndarray:
        return np.array([row[key] for row in fixture["rows"]])

    arrays = dict(
        action=column("action"),
        reward=column("reward"),
        pscore=column("observed_propensity"),
        estimated_rewards_by_reg_model=column("q_hat")[:, :, None],
    )
    methods = dict(
        dm=DirectMethod(),
        dr=DoublyRobust(),
        ipw=InverseProbabilityWeighting(),
        snipw=SelfNormalizedInverseProbabilityWeighting(),
        switch_dr=SwitchDoublyRobust(lambda_=float(fixture["settings"]["switch_tau"])),
    )
    for name, model in methods.items():
        observed = {}
        for side in ("target", "reference"):
            observed[side] = model.estimate_policy_value(
                action_dist=column(side + "_probability")[:, :, None], **arrays
            )
        observed["uplift"] = observed["target"] - observed["reference"]
        for quantity, value in observed.items():
            np.testing.assert_allclose(
                value, fixture["expected"][quantity][name]["value"], atol=1e-12, rtol=0
            )
        print(name, observed)


if __name__ == "__main__":
    check()

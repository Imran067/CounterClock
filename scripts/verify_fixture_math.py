#!/usr/bin/env python3
"""Verify analytical fixtures with stdlib rational arithmetic, without the app.

This verifies the build kit's expected numbers. It is not a test run of the
CounterCheck implementation and does not produce experimental evidence.
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from itertools import product
from pathlib import Path


def fraction(value: object) -> Fraction:
    """Read decimal inputs exactly, including JSON floats parsed as strings."""
    return Fraction(str(value))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_fixture(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"), parse_float=str)
    require(
        data["provenance"]["role"] == "analytical_fixture_not_experiment",
        f"{path.name}: fixture provenance must be explicit",
    )
    return data


def check_number(actual: Fraction, expected: dict, label: str) -> None:
    require(actual == fraction(expected["exact"]), f"{label}: exact fraction differs")
    require(
        math.isclose(
            float(actual), float(expected["value"]), rel_tol=1e-12, abs_tol=1e-12
        ),
        f"{label}: stored decimal differs from its exact fraction",
    )


def evaluate_rows(rows: list[dict], policy_key: str, tau: Fraction) -> dict:
    """Small exact-arithmetic reference, separate from production float code."""
    count = len(rows)
    weights = []
    model_values = []
    corrected = []
    switched = []
    weighted_rewards = []
    for row in rows:
        action = row["action"]
        reward = fraction(row["reward"])
        propensity = fraction(row["observed_propensity"])
        policy = [fraction(x) for x in row[policy_key]]
        predictions = [fraction(x) for x in row["q_hat"]]
        behavior = [fraction(x) for x in row["behavior_probability"]]
        require(sum(policy) == 1, "Policy must sum to one")
        require(sum(behavior) == 1, "Behavior policy must sum to one")
        require(propensity == behavior[action], "Observed propensity misaligned")
        require(propensity > 0, "Observed propensity must be positive")
        weight = policy[action] / propensity
        prediction = sum(p * q for p, q in zip(policy, predictions, strict=True))
        residual_correction = weight * (reward - predictions[action])
        weights.append(weight)
        model_values.append(prediction)
        corrected.append(prediction + residual_correction)
        switched.append(prediction + (residual_correction if weight <= tau else 0))
        weighted_rewards.append(weight * reward)
    return {
        "values": {
            "dm": sum(model_values) / count,
            "ipw": sum(weighted_rewards) / count,
            "snipw": sum(weighted_rewards) / sum(weights),
            "dr": sum(corrected) / count,
            "switch_dr": sum(switched) / count,
        },
        "diagnostics": {
            "weight_sum": sum(weights),
            "max_weight": max(weights),
            "ess": sum(weights) ** 2 / sum(w * w for w in weights),
        },
        "weights": weights,
        "dr_scores": corrected,
    }


def verify_ope(path: Path) -> None:
    data = load_fixture(path)
    rows = data["rows"]
    expected = data["expected"]
    tau = fraction(data["settings"]["switch_tau"])
    target = evaluate_rows(rows, "target_probability", tau)
    reference = evaluate_rows(rows, "reference_probability", tau)
    observed_mean = sum(fraction(row["reward"]) for row in rows) / len(rows)
    check_number(
        observed_mean, expected["observed_logger_reference"], "observed logger mean"
    )
    for name, result in (("target", target), ("reference", reference)):
        for method, actual in result["values"].items():
            check_number(actual, expected[name][method], f"{name}.{method}")
        for diagnostic, actual in result["diagnostics"].items():
            check_number(
                actual,
                expected[f"{name}_diagnostics"][diagnostic],
                f"{name}.{diagnostic}",
            )
        for key in ("weights", "dr_scores"):
            for i, actual in enumerate(result[key]):
                check_number(actual, expected[f"{name}_{key}"][i], f"{name}.{key}.{i}")
        dm_limit = evaluate_rows(rows, f"{name}_probability", Fraction(0))
        dr_limit = evaluate_rows(rows, f"{name}_probability", Fraction(10**10))
        require(dm_limit["values"]["switch_dr"] == result["values"]["dm"], "tau=0")
        require(dr_limit["values"]["switch_dr"] == result["values"]["dr"], "tau=large")
    for method, actual in target["values"].items():
        check_number(
            actual - reference["values"][method],
            expected["uplift"][method],
            f"uplift.{method}",
        )
        check_number(
            actual - observed_mean,
            expected["observed_logger_uplift"][method],
            f"observed_logger_uplift.{method}",
        )
    paired = [x - y for x, y in zip(target["dr_scores"], reference["dr_scores"], strict=True)]
    for i, actual in enumerate(paired):
        check_number(actual, expected["paired_dr_uplift_scores"][i], f"paired_dr.{i}")
    require(
        sum(paired) / len(paired) == target["values"]["dr"] - reference["values"]["dr"],
        "Mean paired score must equal estimator difference",
    )
    print(f"PASS {path.name}: exact estimator values, paired effects, and diagnostics")


def verify_simpson(path: Path) -> None:
    data = load_fixture(path)
    before = [fraction(x) for x in data["before_population"]]
    after = [fraction(x) for x in data["after_population"]]
    rewards = [
        [fraction(x) for x in row] for row in data["expected_reward_by_segment_action"]
    ]
    reference = [fraction(x) for x in data["reference_policy"]]
    target = [fraction(x) for x in data["target_policy"]]
    for distribution in (before, after, reference, target):
        require(sum(distribution) == 1, "Fixture distribution must sum to one")

    def integrate(population: list[Fraction], policy: list[Fraction]) -> Fraction:
        return sum(
            population[x] * policy[a] * rewards[x][a]
            for x in range(len(population))
            for a in range(len(policy))
        )

    before_ref = integrate(before, reference)
    before_target = integrate(before, target)
    after_target = integrate(after, target)
    calculated = {
        "before_reference_value": before_ref,
        "before_target_value": before_target,
        "after_target_value": after_target,
        "policy_uplift_at_before_population": before_target - before_ref,
        "naive_gap": after_target - before_ref,
        "composition_contribution": after_target - before_target,
        "reward_drift_contribution": Fraction(0),
        "uplift_percentage_points": 100 * (before_target - before_ref),
        "naive_gap_percentage_points": 100 * (after_target - before_ref),
    }
    for name, actual in calculated.items():
        check_number(actual, data["expected"][name], name)
    require(
        calculated["naive_gap"]
        == calculated["policy_uplift_at_before_population"]
        + calculated["composition_contribution"]
        + calculated["reward_drift_contribution"],
        "Decomposition must close exactly",
    )
    require(calculated["naive_gap"] > 0, "Expected naive gap must be positive")
    require(calculated["policy_uplift_at_before_population"] < 0, "True uplift negative")
    print(f"PASS {path.name}: exact population integration and decomposition")


def enumerate_box(
    values: list[Fraction], propensities: list[Fraction], level: Fraction
) -> tuple[Fraction, Fraction]:
    """Exhaust all corners; intentionally do not use the production sort/scan."""
    require(level >= 1, "Sensitivity level must be at least one")
    require(len(values) <= 12, "Exhaustive fixture solver is only for tiny examples")
    lower = [1 + (1 / p - 1) / level for p in propensities]
    upper = [1 + level * (1 / p - 1) for p in propensities]
    ratios = []
    for bits in product((False, True), repeat=len(values)):
        weights = [upper[i] if bit else lower[i] for i, bit in enumerate(bits)]
        ratios.append(sum(w * value for w, value in zip(weights, values, strict=True)) / sum(weights))
    return min(ratios), max(ratios)


def verify_sensitivity(path: Path) -> None:
    data = load_fixture(path)
    actions = data["action"]
    rewards = [fraction(x) for x in data["reward"]]
    propensities = [fraction(x) for x in data["nominal_observed_propensity"]]
    target = fraction(data["target_action_one_probability"])
    reference = fraction(data["reference_action_one_probability"])
    contributions = {
        "target_value": [
            2 * (target if a else 1 - target) * r for a, r in zip(actions, rewards, strict=True)
        ],
        "reference_value": [
            2 * (reference if a else 1 - reference) * r
            for a, r in zip(actions, rewards, strict=True)
        ],
        "shared_weight_uplift": [
            2 * (target - reference) * (2 * a - 1) * r
            for a, r in zip(actions, rewards, strict=True)
        ],
    }
    previous = {}
    for point in data["grid"]:
        level = fraction(point["lambda"])
        for name, values in contributions.items():
            lower, upper = enumerate_box(values, propensities, level)
            check_number(lower, point["expected"][name]["lower"], f"{name}.{level}.lower")
            check_number(upper, point["expected"][name]["upper"], f"{name}.{level}.upper")
            if name in previous:
                old_lower, old_upper = previous[name]
                require(lower <= old_lower and upper >= old_upper, "Bounds must expand")
            if level == 1:
                require(lower == upper, "Lambda one must collapse")
            previous[name] = lower, upper
    snipw_values = {}
    for name, policy in (("target", target), ("reference", reference)):
        weights = [(policy if a else 1 - policy) / p for a, p in zip(actions, propensities, strict=True)]
        value = sum(w * r for w, r in zip(weights, rewards, strict=True)) / sum(weights)
        snipw_values[name] = value
        check_number(value, data["expected"][f"nominal_{name}_snipw"], f"snipw.{name}")
    check_number(
        snipw_values["target"] - snipw_values["reference"],
        data["expected"]["nominal_snipw_uplift"],
        "snipw.uplift",
    )
    nominal_msm, _ = enumerate_box(contributions["target_value"], propensities, Fraction(1))
    require(nominal_msm != snipw_values["target"], "Fixture must catch wrong normalization")
    # The minimum numerator crosses zero when 1+4/Lambda = 1+Lambda/4.
    # All weights have a positive denominator, so the positive root is Lambda=4.
    tipping_point = Fraction(4)
    check_number(tipping_point, data["expected"]["improvement_tipping_point"], "tipping")
    neighborhoods = (
        (Fraction(3999, 1000), 1),
        (Fraction(4), 0),
        (Fraction(4001, 1000), -1),
    )
    for level, expected_sign in neighborhoods:
        lower, _ = enumerate_box(contributions["shared_weight_uplift"], propensities, level)
        sign = (lower > 0) - (lower < 0)
        require(sign == expected_sign, "Tipping point neighborhood has wrong sign")
    calibration = data["calibration_case"]
    latent_probability = [fraction(x) for x in calibration["u_probability"]]
    true_probabilities = [
        [fraction(x) for x in row]
        for row in calibration["true_action_one_probability_by_x_u"]
    ]
    nominal = [fraction(x) for x in calibration["nominal_action_one_probability_by_x"]]
    ratios = []
    for x, conditional in enumerate(true_probabilities):
        require(
            sum(p * e for p, e in zip(latent_probability, conditional, strict=True)) == nominal[x],
            "Nominal propensity must integrate the hidden state",
        )
        nominal_odds = nominal[x] / (1 - nominal[x])
        for e in conditional:
            ratio = (e / (1 - e)) / nominal_odds
            ratios.extend((ratio, 1 / ratio))
    level = max(ratios)
    check_number(level, calibration["expected_lambda_true"], "injected_lambda")
    for x, conditional in enumerate(true_probabilities):
        for e in conditional:
            for p_nominal, p_true in ((nominal[x], e), (1 - nominal[x], 1 - e)):
                lower = 1 + (1 / p_nominal - 1) / level
                upper = 1 + level * (1 / p_nominal - 1)
                require(lower <= 1 / p_true <= upper, "Oracle weight outside sensitivity set")
    print(f"PASS {path.name}: exhaustive extrema, normalization, tipping, and calibration")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "fixtures",
    )
    args = parser.parse_args()
    verify_ope(args.fixtures_dir / "hand_calculated_ope.json")
    verify_simpson(args.fixtures_dir / "simpson_expected.json")
    verify_sensitivity(args.fixtures_dir / "sensitivity_expected.json")
    print("Analytical fixtures verified; this does not verify the unbuilt application.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

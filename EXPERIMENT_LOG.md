# Experiment and conclusion journal

## Initial state

No application experiment has run. The fixtures are analytical examples, not measured benchmark results. This journal will preserve the predeclared design and actual findings of baseline studies, stress tests, coverage studies, and novelty candidates.

## Design record: write before final evaluation

```text
Experiment ID and timestamp/timezone:
Related requirement / novelty candidate:
Question and hypothesis:
Method and unchanged baseline:
Estimand, population, reward unit, and eligible cohort:
Dataset source/checksum and scenario/configuration:
Development/tuning data and frozen final-evaluation data/seeds:
Metrics and direction of desired improvement:
Primary analysis and meaningful comparison criterion:
Secondary metrics / exploratory analyses:
Planned workload and resource limits:
Command or reproducible invocation:
Known assumptions and possible failure conditions:
Code revision / dependency identity:
```

## Outcome record: append after execution

```text
Experiment ID:
Actual run command, configuration, seeds, start/end time:
Execution status: completed | partial | failed | blocked
Attempted / successful / failed replication counts:
Artifacts and run IDs:
Observed metrics with uncertainty where appropriate:
Baseline comparison and ablations:
Unexpected findings / failures:
Implementation validity checks:
Hypothesis conclusion: supported | not_supported | inconclusive
Scope of that conclusion:
Limitations, possible confounding, and remaining uncertainty:
Decision: keep | revise | reject | investigate_further
Related implementation attempt and commit:
```

## Rules

Freeze the final comparison before seeing final-evaluation outcomes. Do not tune on oracle evaluation truth or select favorable seeds. Development experiments can inform the next hypothesis, but record the separation and retain the previous results. Preserve all failed runs in summaries and specify the denominator of every coverage/error rate.

A negative scientific result can be a correct implementation and a useful finding. State both conclusions. Do not infer originality from measured improvement alone; link the prior-work analysis in `docs/NOVELTY_AND_ABLATIONS.md`.

## Experiments

No experiment entries yet.
## 1 • 2026-12-12T13:49:42+05:30
Development smoke, seed 2026. artifacts/slice/evaluation/comparison.csv shows observed +3.75 pp and before IPW −1.0875 pp. One pipeline check only. Next test DR arithmetic and average behavior over 10 development seeds 100–109, smoke settings.
## 2 • 2026-12-12T13:51:09+05:30
Development 10/10 smoke seeds 100–109 via generate → cross_fit → scores, tau 10. DR uplift in seed order −.003809, −.011076, −.003264, −.009121, −.007044, −.012888, −.014156, −.003173, −.014787, −.005770. Mean −.008509 against −.0072. Direction consistent, small pilot cannot certify calibration. Next preliminary percentile coverage on same seeds, 50 draws.
## 3 • 2026-12-12T13:53:21+05:30
Preliminary DR intervals via infer on configs/smoke.yaml seeds 100–109. 9/10 covered (108 missed), 50 draws only. Not final evidence. OBD comparison registered for configs/obd.yaml both directions, no selection, descriptive sample only. Compare target estimates with opposite arm and flag sparse rewards and reconstruction mismatch.

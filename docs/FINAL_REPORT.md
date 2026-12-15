# CounterCheck • evidence report

## Decision and estimand

The synthetic demo meets the official MVP. A target that chooses A1 with probability .8 replaces the .2 reference on the **before** population (20% heavy). The unit is immediate reward per logged decision. The after sample is 80% heavy. The observed gap is +2.97 percentage points (pp) in the 20,000-row-per-period seed 2026 run. Before-population cross-fitted DR gives −0.914 pp with a paired 95% interval of [−1.266, −0.559] pp. Exact integration gives −0.72 pp policy, +4.32 pp composition and zero drift, in that order. This explains the reversal without identifying long-run effects. See [verdict card](../artifacts/simpson/verdict.html) and [record](../artifacts/simpson/run.json).

## B01 • independent replications within each scenario

[Study settings](../artifacts/coverage/study.json) freeze 0–99 per scenario, 500 draws per fit and DR as primary. All 700 completed. Shared seeds across scenarios allow comparisons but do not give 700 independent draws of a single parameter. RMSE and mean width are in pp. Counts refer to the paired DR effect, with 95% Wilson limits for coverage. Abstentions include inconclusive intervals and diagnostic refusals.

| Scenario | RMSE | Width | Coverage / 100 (Wilson %) | Abstained |
|---|---:|---:|---:|---:|
| Simpson | .150 | .657 | 97 (91.5–99.0) | 0 |
| Drift | .150 | .657 | 97 (91.5–99.0) | 0 |
| Weak overlap | 1.516 | 3.901 | 92 (85.0–95.9) | 100 |
| Action-only logistic | .234 | 1.063 | 99 (94.6–99.8) | 28 |
| Rare clicks | .057 | .214 | 92 (85.0–95.9) | 76 |
| Hidden confounding | 2.420 | .731 | 0 (0–3.7) | 100 |
| Uniform replay | .119 | .463 | 96 (90.2–98.4) | 0 |

- DR and SNIPW both beat naive uplift RMSE on Simpson, drift and uniform replay. Neither did for rare clicks (.0538 pp naive versus .0567 DR and .0579 SNIPW). The other three scenarios lack a matched naive baseline. Drift only affects after outcomes, so its before analysis repeats Simpson. Uniform deterministic replay target RMSE was .140 pp. Its stochastic reference precludes replay uplift.
- DR met the empirical 90–100% criterion in six scenarios. Under injected confounding marginal logging probabilities cannot remove selection on hidden outcomes. DR bias was +2.412 pp. Replacing denominators with hidden-state probabilities **only in a separate evaluator diagnostic** reduced bias to +.007 pp. This information is unavailable in real use.
- Under context-dependent selection DM bias fell from +3.214 to +.184 pp when logistic features included context and interaction. DR bias was +.012 versus +.013 pp. Poor overlap yielded mean target ESS 24.6 out of 20,000. Switch-DR with fixed threshold 10 covered only 8/100 there and 0/100 under misspecification. Removing the correction can introduce bias.
- Fixed-nuisance percentiles condition on predictions and frozen policies. They miss training uncertainty, especially for DM (3/100 Simpson coverage). No finite-sample coverage claim follows. The separate truncated-IPW target lower bound failed 0/600 eligible trials, with cap 20 and delta .05. Conservatism can make a bound uninformative. No confounded or OBD guarantee.
- At calibrated Λ all 700 empirical true-weight objectives and weights were contained. Population uplift was inside 100/100 confounded envelopes at Λ≈15.2773, beyond the demo grid. The other six scenarios had zero population matches at Λ=1, where each empirical envelope collapses to a noisy point. This measures sensitivity without sampling uncertainty. In the main demo, normalized harm first lost its sign between 1.5 and 2.

[Per-seed table](../artifacts/coverage/runs.csv), [metrics](../artifacts/coverage/metrics.csv), [checks](../artifacts/coverage/checks.csv), [coverage plot](../artifacts/coverage/figures/coverage.png), [failures](../artifacts/coverage/failures.json). The method-level abstentions column repeats the primary DR decision count. Attempt files retain folds and seeds. Sum of successful replication timings was 126.2 s, resumed process peak RSS 457448 KiB. The summary elapsed time covers the resumed invocation only.

## Full-release follow-up

[Study F01](FULL_OBD.md) processed 26,892,285 archive records and evaluated every eligible first-slot row across three campaigns. Both directions in campaign `all` showed narrower intervals and closer agreement with the opposite arm than in the sample. The click count cleared the threshold in every campaign. BTS reconstruction and support problems remained, so all six decisions were withheld.

## Original sample limitations

Both directions ran on the [official sample](https://github.com/st-tech/zr-obp/tree/8cbd5fa4558b7ad2ba4781546d6604e4cc3e07c4/obd), campaign all, position 0 of three, 80 items, inclusive common window 2019-11-24 00:04:18.003510 to 2019-11-30 23:52:40.029821 UTC. Day-group fits are retrospective. Six-hour blocks approximate dependence without user identifiers. Target minus observed source uses paired rows. The opposite arm is a noisy comparator with separate sampling uncertainty.

| Source → target | Rows / clicks | DR target | Observed opposite | DR effect (95% interval), pp | ESS |
|---|---:|---:|---:|---:|---:|
| [Random → frozen BTS](../artifacts/obd/random_to_bts/verdict.html) | 3321 / 13 | .162% | .327% | −.230 [−.371, −.086] | 642 |
| [BTS → Random](../artifacts/obd/bts_to_random/verdict.html) | 3360 / 11 | .412% | .391% | +.085 [−.248, +.586] | 85 |

**No reliable verdict in either direction.** Both fail the 20-click check. The BTS source also lacks verified full support. OBP 0.5.7 produced a stable Monte Carlo table across two draws (max difference .00171), yet the maximum logged discrepancy was .94635. A static prior cannot reproduce those varying probabilities. Intervals condition on the frozen policy. Exact historical BTS equivalence remains unresolved. The full corpus was outside this sample run. See each audit.json for early/late identities and provenance. Multi-action sensitivity is unsupported.

## Contribution, readiness and remaining scope

[The C01 study](NOVELTY_AND_ABLATIONS.md) tested the same paired DR interval with and without the diagnostic gate on 100 new seeds. Neither rule made any wrong claims. The gate dropped decisions from 67 to 47, including every weak-overlap decision. Its proposed benefit failed the registered criterion. The contribution is the auditable integration and evaluation. No new estimator or general safety improvement is established.

[The offline trial](../OFFLINE_READINESS.md) passed under application-only TCP denial and separate Chrome page restrictions. Device-wide disconnection remains unverified. The native CPU implementation and isolated legacy export follow D03–04. The official sample supports both workflows, but sparse rewards and imperfect BTS reconstruction prevent a conclusive real-data validation. The abstract's universal performance hopes were not reproduced. Do not generalize to full slates, hidden bias in OBD, new populations or other time windows.

### C02 follow-up

A [follow-up model comparison](STUDY_RESULTS.md) ran 300 additional paired trials. Logistic C02 increased RMSE 6.51% versus LightGBM C02 in the primary test. Secondary reductions of 58.07% on reversed rewards and 18.48% at moderate overlap do not support a universal switch. See the [judging review](JUDGING.md) for scope and presentation risks.

The [registered signed contrast study](NOVELTY_AND_ABLATIONS.md) completed 900 fresh simulations. In 300 poor-overlap runs the candidate reduced RMSE by 26.37% versus DR, with higher absolute bias. DM and Switch-DR had slightly lower RMSE than the candidate. In the exploratory full OBD comparison, C02 and DRos were effectively tied. Keep DR primary. The limited benefit does not establish originality or broad superiority.

## Requirement evidence

The commands and revisions for these checks are in [the implementation journal](../IMPLEMENTATION_LOG.md). The studies and qualifications are in [the experiment journal](../EXPERIMENT_LOG.md). Unless stated otherwise synthetic evidence uses configs/simpson.yaml and real evidence uses configs/obd.yaml. [Local hashes and sizes](../artifacts/evidence-manifest.json) index the saved evidence.

| IDs | Status | Evidence and limits |
|---|---|---|
| R01, R05, R17 | Verified | Demo above and tests/test_simulator.py, ordered expectations and separate noisy observations. |
| R02, R23, R28 | Verified on this Ubuntu machine | Stage 7 clean-env, CLI parity and project-local outputs. |
| R03, R04, R07, R13 | Verified | tests/test_math.py, tests/test_pipeline.py, compat/parity.py, fold manifests. Logistic includes interaction. Switch bias remains visible. |
| R06, R18 | Verified | B01 seven scenarios, paired full-feature control and restricted target-only replay. |
| R08, R12, R14 | Verified within assumptions | tests/test_inference.py, paired rows or blocks, separate bounded target value. No OBD guarantee. |
| R09, R10, R11 | Verified on sample and full release | tests/test_obd.py, tests/test_missing.py, sample audits and [six F01 comparisons](FULL_OBD.md). To assess exact historical BTS correspondence obtain time-indexed deployed policy probabilities. |
| R15, R16, R20 | Verified for binary synthetic | tests/test_sensitivity.py and checks.csv. A multi-action extension would need a new derivation. |
| R19 | Verified evaluation, mixed scientific result | B01, 100 seeds per scenario. Confounded coverage failed and rare-click accuracy missed. |
| R21, R22 | Verified | tests/test_ui.py, offline screenshots and saved HTML including appended methods. |
| R24, R25 | Verified locally | Git log and both root journals. No push. Original README material remains unstaged. |
| R26 | Verified study, hypothesis rejected | C01 pairs and thresholds in novelty report. |
| R27 | Verified for scoped checks, broader rehearsal pending | Follow manual steps in OFFLINE_READINESS.md to assess physical disconnection. |

## Follow-up on unresolved limitations

- The [C01 extension](NOVELTY_AND_ABLATIONS.md) met its calibration criterion in 100 fresh confounded trials. Every DR interval missed the true effect. The separate region at Λ 16 covered it in every trial with 49.69 pp mean width and no definite signs. This leaves DR's coverage failure intact.
- The [two BTS forecasts](FULL_OBD.md) used past actions and probabilities. Completion reduced average factual propensity error 85–90% against the frozen prior across campaigns. Residual mismatch and predicted zeros prevent exact reconstruction. All six verdicts remain withheld.
- The [expanded offline rehearsal](../OFFLINE_READINESS.md) exercised full-release saved results and the [follow-up evidence](STUDY_RESULTS.md). Device-wide verification remains open. The scientific contribution is the tested diagnostic comparison. General superiority and first-in-literature originality remain unestablished.

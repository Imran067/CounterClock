# Testing, evaluation, and acceptance evidence

Status: implementation and research acceptance plan. The supplied analytical fixtures and their verifier are usable now; they do not establish that the future application works. Numerical definitions and assumptions are authoritative in [the statistical specification](03_STATISTICAL_SPEC.md). Real-data requirements are in [the OBD protocol](05_OBD_PROTOCOL.md).

## 1. What the kit already provides

Run this from the extracted repository root using ordinary Python; no project packages are required:

```bash
python scripts/verify_fixture_math.py
```

The script reads three JSON files and independently recomputes their expected quantities with standard-library `Fraction` arithmetic. The sensitivity solver enumerates all box corners rather than using the application's planned sort-and-scan algorithm. Its final message explicitly distinguishes fixture verification from testing the application.

| Fixture | Scientific risk it addresses | What its expected values mean |
| --- | --- | --- |
| `fixtures/hand_calculated_ope.json` | Action indexing, normalization, residual correction, threshold behavior, paired uplift, ESS, and observed-logger comparison | Values of named estimators on four fixed rows and supplied prediction numbers. They are not oracle causal truth or measured model performance. |
| `fixtures/simpson_expected.json` | Mixing policy values with effects, population shift, incorrect units, and decomposition arithmetic | Exact population expectations under a fully specified finite synthetic model. They are not sampled run outputs. |
| `fixtures/sensitivity_expected.json` | Confusing the MSM normalization with SNIPW/DR, optimizing two independent policies instead of shared weights, missed scan endpoints, and incorrect Lambda calibration | Exact extrema over a finite sample's empirical uncertainty box, plus a finite hidden-state calibration example. They are not population confidence intervals. |

Each file declares `provenance.role="analytical_fixture_not_experiment"`. Preserve that field when importing fixtures. Never put these fixed results into a dashboard and label them a newly computed experiment. The production application should have its own tests comparing its floating-point outputs with the stored analytical fractions/decimals; it must not import the verifier as its estimator implementation.

## 2. Test strategy

Use tests to protect statistical meaning, data integrity, and the actual workflow. The main layers are:

1. **Deterministic numerical checks:** independent tiny fixtures, exact finite-model integration, known limits, failure behavior, and independent sensitivity optimization.
2. **Information-boundary checks:** cross-fitting, oracle separation, frozen target policies, and dataset/feature alignment.
3. **Integration checks:** CLI input-to-artifact flow, schema validation, reproducibility, report rendering, dashboard display, and documented failure paths.
4. **Research experiments:** repeated independent simulations, coverage/width, accuracy, stress sweeps, and actual OBD benchmarks. Research outcomes are reported honestly; an unfavorable outcome is not silently changed into a passing test.

Keep unit tests fast and deterministic. Use separate markers or commands for slow, OBD, legacy-compatibility, and browser/UI checks. Do not make ordinary offline tests download a dataset or depend on external credentials. A skipped external test must state its precise missing prerequisite.

## 3. Required numerical checks

### Estimators and reference modes

- All five estimators must match the hand fixture for target, fixed reference, and their difference. Match diagnostics and row-level DR contributions as well as final averages.
- For `reference_kind="fixed_policy"`, identical target/reference probability arrays and shared predictions produce exactly zero paired uplift, including in every bootstrap replicate.
- For `reference_kind="observed_logger"`, the reference is the factual reward mean and the DR uplift score is `z_target - R`. The identical-policy zero test above does not apply to this distinct finite-sample estimator construction.
- `tau=0` gives DM and sufficiently large `tau` gives DR. Rows exactly at `tau` use the correction (`<=`). Include zero target probability and mixed high/low weights.
- Verify the DR identity by exact expectation over a tiny unconfounded context/action/reward model: correct propensity with a deliberately wrong fixed reward model still gives the target value; a correct reward model with an incorrect positive propensity input also gives it. State the assumptions. Do not turn this into a claim that hidden confounding is solved by ordinary DR.
- Test SNIPW's ratio directly. Do not assert exact finite-sample unbiasedness. All-zero weights produce unavailable SNIPW and ESS.
- Check that an IPW/DR estimate outside `[0,1]` remains visible rather than being silently clipped. The sensitivity fixture deliberately includes an empirical value endpoint above one.
- Equal positive weights produce `ESS=n`; one nonzero weight produces `ESS=1`; rescaling all weights leaves ESS unchanged. DM's associated policy overlap diagnostic must not be labeled a DM weighting mechanism.
- Replay runs only under a verified uniform logger and a deterministic target; unsupported modes and zero accepted rows return a precise status.
- The replay preset has a supported deterministic target and an unsupported stochastic fixed reference. Check that its target value can be present while replay `reference_value`, `uplift`, and uplift intervals are unavailable with a reason. Other estimators still produce their paired uplifts; the pipeline must not silently change reference mode or hide the supported target-only replay result.

### Contracts and invalid inputs

Reject shape mismatches, nonfinite numbers, negative probabilities, non-normalized policy rows, observed propensities outside `(0,1]`, invalid reward ranges, out-of-universe actions, incorrect action maps, inconsistent positions, missing required provenance, and empty evaluation sets. Distinguish proven lack of support from support that cannot be verified. Never report support merely because every observed-action propensity is positive.

Tests must detect a target action that is absent from a capped sample but present in the canonical action universe. They must also detect a nonzero target probability for an action known to have zero logging probability. Do not repair these cases with an epsilon or by dropping the action.

### Simulator and information separation

- Exact Simpson integration must match every fixture value, including `-0.72` percentage points for policy uplift and `+3.60` percentage points for the naive gap.
- The ordered policy/composition/drift components must sum to the total difference. Changing the model-misspecification control must not alter the generating reward law.
- Naive/decomposition output must become unavailable when the before logger differs from the fixed reference and no separate reference rollout exists. In particular, overlap or hidden-assignment stress must not compare a logger mean with an oracle reference-policy decomposition.
- `reward_scale` acts on the base probability before the logit; reject scaled probabilities outside `(0,1)`. The logger base probability is configurable, and replay's `0.5` value must produce a uniform logger when other assignment effects are zero.
- Binary logistic `context_and_action` includes `X*A`. An action-only misspecification demonstration needs a context-dependent logger or another specified source of value bias; randomized action assignment with constant intervention policies is not enough.
- A changed seed changes sampled rows but not the configured exact population expectations. Repeating one seed/configuration reproduces the same sampled data.
- Estimator inputs must exclude hidden `U`, unrealized rewards, true conditional reward arrays, exact values, and held-out evaluation-arm rewards. Inspect actual call arguments or use a deliberately inaccessible oracle wrapper.
- Fit encoders, imputers, model hyperparameters, and reward models within training folds. Use a sentinel or memorizing model to show that a held-out row's reward cannot influence its own prediction through preprocessing or training.
- If groups are available, keep every group's rows together. In refit bootstrap mode, duplicates of an original row/group must not leak across nuisance-training and evaluation folds.
- All-zero or all-one training labels must take the documented fold-only fallback. Verify that class-probability column order is handled correctly.

## 4. Uncertainty and sensitivity checks

### Bootstrap

Use known small score arrays and fixed replicate index lists to verify percentile construction. Verify that target and reference use the same resample and that SNIPW recomputes its denominators. Test the specified quantile convention, invalid-replicate handling, returned level, resampling-unit metadata, mode, and actual bootstrap count.

For a separate A/B reference, resample within each arm rather than pairing unrelated observations. Keep filtering, cohort/window selection, and target-policy construction fixed according to the protocol. Fixed-nuisance bootstrap outputs must say that nuisance models and target-policy construction were not refitted.

### High-confidence lower bound

The implemented method is the constant-cap truncated-IPW empirical-Bernstein bound in the statistical specification and decision D11. Check its arithmetic on fixed arrays, `n<2` rejection, positive cap, correct `delta` range, finite variance, and the lower clipping at zero. Confirm that the cap is prespecified or chosen with the documented independent/corrected procedure.

Known-invalid propensity assumptions, unsuitable dependence, and negative DR score inputs must not receive this bound's formal guarantee. A positive target lower bound alone is not an improvement guarantee over a nonzero reference. If implementing the conservative uplift bound, test the `delta/2` allocation and complement-reward reference construction.

### Binary MSM sensitivity

Compare the production sort-and-scan method against the fixture's exhaustive corner values. Also test tiny additional deterministic arrays with ties, all-zero rewards, mixed signed uplift contributions, equal outcomes, highly unequal nominal probabilities, and all-upper/all-lower optimum boundaries. Exhaustive validation should use at most 12 rows.

Check all of these behaviors:

- Lambda 1 collapses to the named globally normalized estimator, not DR or ordinary SNIPW.
- Increasing Lambda never raises the lower endpoint or lowers the upper endpoint beyond numerical tolerance.
- One shared uncertain weight vector defines uplift; independent endpoint subtraction is not substituted.
- All positive-probability hidden states are used to calculate injected Lambda. The empirical maximum over sampled states is not sufficient.
- At injected Lambda, every oracle inverse propensity lies in its interval, and the **empirical oracle-weight objective** lies between the optimizer's extrema.
- Tipping semantics distinguish already nonpositive, bracketed crossing, refined crossing, and no crossing in the tested range. The fixture's exact crossing is Lambda 4.
- A multi-action/OBD request returns unsupported with an explanation. It never falls through to the binary implementation.

Finite-sample population-truth containment is assessed by repeated simulation. It is not substituted for the deterministic optimizer test, and it is not promised to hold on every sample.

## 5. Real-data adapter and compatibility checks

Use a tiny **synthetic schema fixture** to check OBD parsing without redistributing or impersonating real logs. Mark it clearly. Verify timestamp preservation, original row identity, campaign matching, action-universe mapping, position conversion before filtering, propensity alignment, click validation, and sample/full provenance. Reject unrelated arm/window combinations.

Test that the importer does not multiply propensity by the A/B-arm selection probability, rank positions after filtering, infer the item universe from a capped sample, or fit separate incompatible action encoders for each arm. Candidate-action reward predictions must use the candidate's features.

The optional Python 3.10 OBP environment supports two separate checks:

1. **Estimator parity:** compare the native implementation with the published OBP version on compatible small arrays, with identical conventions and position treatment. Numerical parity is useful additional evidence, not a substitute for independent mathematical tests.
2. **BTS policy export:** validate array shape and canonical action/position order, normalized columns, prior hash, version, simulation count, seed, and reconstruction label. Compare independent exports or larger simulation counts to measure Monte Carlo stability, and compare the table to logged BTS propensities without hiding mismatch.

A compatibility failure must not block the core synthetic application. It does block any claim that the failed compatibility check or exact OBD target reconstruction has been verified.

## 6. Predeclared experiment matrix

Freeze configurations, policies, seed lists, method/threshold choices, diagnostic gates, and output conventions before final runs. Every estimator in one scenario/seed uses the same logged dataset and, where relevant, the same out-of-fold predictions. Use independent seeds across replicated datasets.

| Experiment | Main question | Required comparison/evidence |
| --- | --- | --- |
| Canonical Simpson case | Can composition reverse a naive conclusion? | Naive gap, common-population policy uplift, exact oracle decomposition, all estimators, paired intervals, and diagnostics. |
| Good overlap | Are the basic estimators implemented and calibrated sensibly? | Error/coverage against exact population truth across seeds; correct probabilities and a well-specified reward model. |
| Poor overlap | Does weak support/concentration become visible? | Weight tails, ESS, interval width, bias/variance, Switch-DR comparison, and abstention frequency. Measure behavior rather than assuming a prescribed winner. |
| Reward-model misspecification | Does the model-dependent bias appear? | Hold the data-generating process and propensities fixed; compare DM and DR with deliberately restricted models. |
| Drift and population mix | Which estimand is being compared? | Separate controls, the declared decomposition, and a warning about transporting results to a new reward regime. |
| Rare clicks | Does sparse reward information weaken the result? | Click counts, fallback frequency, bootstrap degeneracy, coverage/width, and runtime. |
| Hidden confounding | Does ordinary OPE fail under its violated assumptions? | Nominal-propensity analysis, separately labeled oracle-propensity diagnostic, exact integrated truth, calibrated Lambda, and sensitivity envelopes. |
| OBD Random to BTS | How well does the actual workflow match the aligned empirical reference? | Source hashes, target-policy identity/approximation, positions/window, both point estimates and uncertainty, and factual-logger uplift if used. |
| OBD BTS to Random | How does the reverse direction behave? | Same audit trail and methods; measure overlap rather than prelabeling it poor. |
| OBD early/late description | How different is the naive gap from the aligned late A/B gap? | Arm/window means and the algebraic combined-shift identity; no exact composition/drift causal split. |

Use `configs/smoke.yaml` for quick workflow checks with two seeds. Use the final coverage configuration for at least 100 declared independent synthetic seeds. The default bootstrap count is 500; 2,000 is an optional higher-precision setting. Record the count actually used. A two-seed run cannot support a coverage statement.

Run the computationally expensive matrix in bounded batches with restartable artifacts. Record actual hardware, thread limits, elapsed time, and peak memory where measured. If the complete matrix is unfinished, report completed/required run counts instead of extrapolating success.

## 7. Metrics and uncertainty in the evaluation itself

For a fixed scenario, estimator, and estimand, save one row per seed, including failed runs. Let `theta_s` be the declared truth for that run and `error_s=estimate_s-theta_s`. For the primary population estimand in one fixed simulator scenario, the truth is constant across seeds; a sample-conditional truth is a separately labeled target.

Report mean signed error (bias), empirical estimator variance, RMSE, mean/median absolute error, interval width, coverage, invalid-run frequency, and abstention frequency. Pair method differences by seed when comparing errors. Relative error requires a predeclared near-zero rule and is secondary to absolute error for small uplifts; never silently add epsilon to its denominator.

For coverage, report `covered_count / valid_interval_count` **and** the failure count and denominator from all attempted seeds. Do not let a method improve its coverage metric by refusing difficult seeds without showing that refusal. An unconditional measure treating invalid intervals as failures can be shown alongside the conditional measure, with a clear label.

Give a binomial uncertainty interval for empirical coverage, such as a named Wilson interval. At 95% coverage with 100 independent replications, the approximate Monte Carlo standard error is 2.18 percentage points. Therefore a result close to a target needs appropriate uncertainty, not a binary boast. Reuse of one real dataset or one empirical reference does not produce 100 independent experiments with exact truth.

The abstract's aim that DR or SNIPW beat naive before/after, and that 95% coverage fall within five percentage points of nominal, is a **research target**. Report whether it occurred for each scenario. Do not tune after viewing the final oracle and then describe the tuned choice as preregistered.

For OBD, call discrepancies “error relative to the observed on-policy reference” or “reference discrepancy,” and include the reference's sampling uncertainty and target-reconstruction mismatch. Do not call repeated subsampling coverage against that same mean exact causal coverage.

## 8. Artifact, UI, and reproducibility checks

Every completed run must carry configuration, seed, data identity, software/code identity, estimator settings, propensity source, reference mode, resampling mode, timestamps, actual sample counts, units, warnings, and statuses. Validate the machine-readable result against the central schema before rendering it.

Verify the main end-to-end path from simulation through evaluation to report and the real-data unavailable path. Tests must check that:

- The displayed primary estimator matches the preregistered method, not the highest estimate or closest oracle value.
- Probabilities, percentages, percentage-point effects, and relative changes are labeled consistently.
- Invalid support suppresses a reliable verdict even when a model prediction is positive.
- A changed control marks prior results as stale until a matching run is complete, or visibly identifies a matching cached run.
- Cache keys include the whole material configuration and code/data identity; cached and current outputs are not mixed.
- The verdict card, CSV/JSON, and dashboard agree on numbers, units, population, reference mode, uncertainty, and status.
- The synthetic demonstration works without network access after installing dependencies.
- Reports can be regenerated from saved results without refitting models or making new random draws.

Use an actual clean environment installed from the recorded lock for final verification. A dependency declaration is not a resolved lockfile. Run the meaningful checks once the relevant behavior is built; repeat or broaden them only to resolve a specific failure, code change, or required gate.

## 9. Completion and evidence ledger

After implementation, the target verification commands include:

```bash
uv run python scripts/verify_fixture_math.py
uv run pytest
uv run ruff check .
```

The application's simulate/evaluate/report/benchmark/OBD/UI commands are documented in the README and must be implemented before claiming those workflows work. Do not interpret this test plan as an existing passing test suite.

Record each requirement in the final report or an evidence ledger with these fields:

| Field | Contents |
| --- | --- |
| `requirement_id` | R01-R28 from the requirements document, with subchecks when useful. R24-R28 include the user's requested workflow. |
| `status` | Planned, implemented, verified, failed, blocked, unsupported, or explicitly deferred. |
| `evidence` | Exact command and result-artifact path, test name, or documented reviewer observation. |
| `configuration` | Seed/configuration/data/code identity needed to reproduce the evidence. |
| `limitations` | Assumptions, sample size, unresolved discrepancies, and external blockers. |
| `next_action` | Concrete missing work for a nonverified requirement. |

The official MVP can be verified before the entire abstract is complete. A full abstract build needs actual real-data evidence for both promised OBD directions, the implemented uncertainty and sensitivity modules within their disclosed scope, stress studies, verdict exports, and a working local demo. If external data or compatibility remains blocked, continue independent work and identify that exact incomplete requirement. A finished interface, a fixture verifier, or favorable synthetic pictures alone does not establish full completion.

## 10. Additional requested evidence

Keep material implementation attempts in [IMPLEMENTATION_LOG.md](../IMPLEMENTATION_LOG.md) and scientific designs/results in [EXPERIMENT_LOG.md](../EXPERIMENT_LOG.md). Their records complement machine-readable run artifacts; they do not replace them. Record milestone commits or precise Git blockers under the root instructions.

Stage 7 produces the baseline evidence report. Stage 8 applies [11_NOVELTY_PROTOCOL.md](11_NOVELTY_PROTOCOL.md), including preregistration, paired ablations where appropriate, bounded compute, and retained negative findings. Stage 9 applies [12_OFFLINE_DEMO_PROTOCOL.md](12_OFFLINE_DEMO_PROTOCOL.md), preserving Codex connectivity during application-only checks and requiring observed evidence before an offline pass. Finalize the report after these stages and show any unfinished scope explicitly.

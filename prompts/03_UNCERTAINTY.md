# Stage 3 prompt: add uncertainty, diagnostics, and honest verdicts

Implement Stage 3 of CounterCheck using the existing scientific core. Work through code, execution, and fixes; do not return only recommendations. Proceed with reversible local work and preserve established scientific contracts.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, applicable nested instructions, and `docs/03_STATISTICAL_SPEC.md`. Also read the relevant contracts, evaluation, and UI/verdict sections in `docs/04_DATA_CONTRACTS.md`, `docs/06_TESTING_AND_EVALUATION.md`, and `docs/07_UI_AND_VERDICT_SPEC.md`. Inspect the current estimator result structure and schema before changing it.

## Implement

Add the specified bootstrap intervals and metadata. Resample target/reference evaluations together on common logged rows; recompute ratio estimators within every replicate. Honor the declared IID, group, or block unit. Distinguish the implemented fixed-nuisance approximation from any full refit mode; never label a frozen-model bootstrap as propagation of model-training uncertainty. In a refit mode, duplicates of an original row/group must not leak across training and held-out folds.

Add all required weight/support diagnostics, configurable documented heuristic gates, and the preregistered DR verdict. Invalid support or unsuitable data must suppress a trusted conclusion. Keep negative, inconclusive, unavailable, and failed results visible. Do not select a different estimator because it looks more favorable or closer to the oracle.

Implement the high-confidence lower-bound construction exactly as specified in `docs/03_STATISTICAL_SPEC.md`, with its valid domain, cap-selection rules, and separate policy-uplift construction. Do not substitute a bootstrap percentile or apply a nonnegative-score theorem to DR residuals. Disable the guarantee when its assumptions fail and give a structured reason.

Validate emitted artifacts against `schemas/run-result.schema.json`. Ensure reports distinguish confidence intervals, high-confidence bounds, heuristic diagnostics, and unavailable sensitivity results.

## Verify

Test paired resampling on known contributions, identical-policy zero differences, SNIPW denominator handling, degenerate replicates, invalid-support abstention, and supported/unsupported lower-bound cases. Run a small end-to-end case and a declared preliminary repeated-simulation experiment. Two-seed smoke execution is not coverage evidence. Record actual bootstrap count and valid replicate count; defaults are not proof of execution. Retain failed replications and report their effect.

## Handoff

Update `PROJECT_STATUS.md` with exact commands, observed interval/diagnostic behavior, files generated, remaining gaps, and the next task. Record interpretation or configuration changes in `DECISIONS.md`. Explain whether intervals condition on fitted nuisance models and which domains support the formal bound. Continue independent work if a particular inference mode is blocked.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

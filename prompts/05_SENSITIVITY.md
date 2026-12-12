# Stage 5 prompt: implement binary confounding sensitivity

Implement and validate Stage 5 in the actual CounterCheck repository. Build the method specified here, not a chart backed by placeholder curves. Continue routine reversible work without repeated permission requests; preserve existing results and contracts.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, applicable nested instructions, and the entire sensitivity section of `docs/03_STATISTICAL_SPEC.md`. Read the relevant data, evaluation, and presentation requirements in `docs/04_DATA_CONTRACTS.md`, `docs/06_TESTING_AND_EVALUATION.md`, and `docs/07_UI_AND_VERDICT_SPEC.md`. Inspect the existing hidden-confounder simulator, oracle boundary, and fixtures.

## Implement

Implement the exact **binary synthetic, globally normalized, box-MSM** value/uplift objectives and sort-and-scan extrema from the specification. Use one shared feasible inverse-propensity vector for the specified uplift objective. Keep this nominal estimator distinct from DR and ordinary target-normalized SNIPW. Do not replace the contract with independently optimized target/reference bounds while retaining the same method name.

Compute the injected mechanism's sensitivity parameter using the same odds restriction as the implemented model. Keep hidden variables and true propensities outside ordinary learner inputs; an oracle-propensity diagnostic must be separately labeled. Produce a validated bound path and correctly represented baseline, crossing bracket, no crossing within range, and undefined/unsupported states.

Show sensitivity envelopes separately from sampling confidence intervals. State the empirical uncertainty set's scope; do not claim sharp population identification or unconditional finite-sample truth coverage. Multi-action OBD sensitivity must return `not_supported` with a reason until a separate derivation and verification exist.

## Verify

Use independent exhaustive corner enumeration on tiny fixtures to check both extrema and the shared-weight uplift. Check the correct Lambda=1 nominal quantity, expansion/nesting over the configured Lambda grid, row permutation invariance, degenerate inputs, and tipping-point semantics. Do not compare Lambda=1 to DR and “fix” the solver to make them agree.

Run confounded and unconfounded synthetic scenarios with recorded seeds. Evaluate finite-sample bound behavior and repeated-run truth inclusion with the qualifications in the spec; do not force each empirical envelope to contain population truth. Verify that the report and JSON preserve supported scope and separate sensitivity from statistical confidence.

## Handoff

Update `PROJECT_STATUS.md` with solver evidence, actual scenario commands/results, artifacts, and remaining limitations. Record methodological changes in `DECISIONS.md`. Keep the OBD unsupported state visible. If a mathematical inconsistency is found, document and resolve it before claiming a valid bound; continue independent reporting/UI work without inventing results.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

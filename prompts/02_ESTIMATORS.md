# Stage 2 prompt: implement and verify the estimator core

Implement Stage 2 in the existing CounterCheck repository. Inspect and extend what is already built; preserve completed work. Do not stop at a plan, scaffolding, or an unexecuted patch. Use the repository's chosen interfaces and continue through routine local decisions without repeated approval questions.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, and `DECISIONS.md`, plus applicable nested instructions. Read `docs/02_ARCHITECTURE.md`, `docs/03_STATISTICAL_SPEC.md`, `docs/04_DATA_CONTRACTS.md`, and `docs/06_TESTING_AND_EVALUATION.md`. Inspect existing estimator/simulator code, the actual CLI, and `fixtures/hand_calculated_ope.json`. The statistical specification is the formula contract; do not infer definitions from method names or copy an unverified implementation.

## Implement

Complete DM, IPW, SNIPW, DR, Switch-DR, and the explicitly restricted replay baseline. Keep numerical functions independent of the UI. Evaluate the target and reference on the same declared population and preserve their paired difference. Handle unavailable ratios, support failures, invalid action maps, and nonfinite inputs explicitly. Do not silently clip, normalize, or floor invalid inputs.

Implement cross-fitted reward prediction with training-fold-only preprocessing, a supported LightGBM path, and a documented deterministic fallback. Handle single-class folds using only training information. Persist fold identities and model settings, keep related observations together when applicable, and predict all candidate actions in bounded batches. Oracle information and held-out target-arm rewards must not enter ordinary estimator fitting or selection.

Add the specified overlap, rare-reward, and model-misspecification scenarios. Keep model misspecification separate from changes to the data-generating truth. Record Switch-DR's configured threshold and keep DR as the preregistered primary method. Attempt small native-to-OBP parity only in the isolated compatible environment when available; a legacy installation problem must not block native correctness.

## Verify

Check independent hand-calculated values and rejection cases before large experiments. Verify Switch-DR boundary behavior, replay's eligibility rules, constant-label folds, action alignment, fold-safe preprocessing, and oracle isolation. Use declared multi-seed tolerance checks for estimator behavior and DR nuisance cases; do not demand favorable outcomes from every stochastic seed or change the fixture to match a buggy implementation. Record parity separately from mathematical correctness and causal validity.

Run the existing synthetic CLI path to confirm the new methods reach validated artifacts and reporting without changing units or estimands.

## Handoff

Update `PROJECT_STATUS.md` with methods implemented, exact meaningful checks and outcomes, available artifacts, limitations, and the next gate. Record any methodology/default change in `DECISIONS.md`. Distinguish implemented, verified, unsupported, and blocked behavior; no successful-looking stubs or invented benchmark numbers may remain.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

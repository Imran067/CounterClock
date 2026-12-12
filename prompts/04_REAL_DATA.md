# Stage 4 prompt: implement the real OBD workflow

Implement Stage 4 in the existing local CounterCheck project. Build and exercise the adapter, policy-artifact workflow, and analyses; do not stop at instructions for someone else. Preserve existing code and proceed with routine local work. External data absence must not block independent adapter and synthetic work.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, applicable nested instructions, and **all of** `docs/05_OBD_PROTOCOL.md`. Read the relevant statistical/data/evaluation contracts in `docs/03_STATISTICAL_SPEC.md`, `docs/04_DATA_CONTRACTS.md`, and `docs/06_TESTING_AND_EVALUATION.md`. Inspect actual local data, manifest fields, and optional legacy-environment files; do not assume OBD is bundled.

## Implement

Build provenance-aware local ingestion with stable row IDs, canonical item mapping, validated action/position conventions, common campaign/time eligibility, safe row caps, and memory-aware batching. Keep raw data out of Git. Use explicitly supplied local data or the documented small official sample after verifying its source and license. Full-data acquisition must be an explicit operation; do not silently download a large corpus.

Implement BTS-to-Random using the canonical uniform target and valid logged denominators. Implement Random-to-BTS using a compact, frozen, provenance-recorded policy export from the isolated compatible environment. Label Monte Carlo reconstruction and audit its correspondence to recorded BTS propensities. Never fit the target to held-out reference rewards or infer a full action distribution from one observed-action probability. If a necessary policy representation is unavailable, expose that exact status.

Follow the protocol's fixed-position design; item-position propensities are not joint-slate probabilities. Keep folds and reward-model training within the behavior arm. Produce policy values/comparisons, empirical on-policy references with uncertainty, diagnostics, the declared early/late descriptive comparison, and metadata sufficient to reproduce the cohort. Do not call arm means exact ground truth or claim an exact real-data composition/drift decomposition.

Implement this target interface and its failure behavior:

```bash
countercheck obd --config configs/obd.yaml --output artifacts/obd
```

It is a planned interface until implemented. Missing data, missing policy artifacts, invalid data, and policy mismatch must remain distinguishable. Real-data failure must never trigger silent substitution of synthetic rows.

## Verify

Test schema/action/position/time/provenance behavior with clearly labeled synthetic adapter fixtures. These checks do not count as real-data evidence. When actual eligible data is available, run both directions on an auditable sample and record all policy/data approximations. Check target-arm leakage, policy normalization, source checksums, cohort alignment, zero/NaN rejection, and unavailable states. Preserve negative or low-information outcomes.

## Handoff

Update `PROJECT_STATUS.md` with exact executed commands, dataset identity, policy-artifact identity, actual real runs, and remaining external blockers. Record methodological deviations in `DECISIONS.md`. A tested adapter with missing actual data is progress, but the real benchmark gate remains blocked. Continue the remaining independent stages.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

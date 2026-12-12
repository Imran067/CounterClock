# Stage 1 prompt: build the first runnable slice

Implement Stage 1 of CounterCheck in the actual local repository. Do the work, run it, fix failures, and save evidence; do not stop after proposing a plan or creating folders. Proceed through routine reversible implementation choices without asking for repeated permission. Preserve existing user work.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, and `docs/01_REQUIREMENTS.md`. Then read `docs/02_ARCHITECTURE.md`, `docs/03_STATISTICAL_SPEC.md`, `docs/04_DATA_CONTRACTS.md`, and the relevant checks in `docs/06_TESTING_AND_EVALUATION.md`. Inspect the existing dependency manifest, configuration files, schema, and fixtures, including `fixtures/simpson_expected.json`. Read applicable nested `AGENTS.md` files before editing their directories. Do not assume an existing scaffold is implemented code.

## Build

Resolve the Python 3.12 core environment and create a real dependency lock/snapshot. Implement the package entry point, strict configuration validation, typed data/output contracts, and run provenance. Isolate optional legacy OBP; it must not block this stage.

Implement the canonical two-action Simpson simulator with independent RNG streams and before/after samples. Save observed logs separately from evaluator-only oracle information. Calculate exact population expectations as specified; retain sample estimates under distinct labels. Implement IPW, the naive comparison, common population metadata, and minimal JSON/CSV/HTML reporting. Unsupported or unimplemented methods must be explicitly unavailable rather than represented by fake values. DR remains the preregistered eventual primary method; this initial IPW slice must not pretend the later verdict machinery is complete.

Make these planned interfaces actually work:

```bash
countercheck simulate --config configs/simpson.yaml --output artifacts/simpson
countercheck evaluate --input artifacts/simpson --config configs/simpson.yaml --output artifacts/simpson/evaluation
countercheck report --input artifacts/simpson/evaluation
```

Before implementation these are interface targets, not commands whose success may be assumed. Report paths actually written. Reject invalid inputs and protect an existing experiment from accidental overwrite.

## Verify

Run a small end-to-end case. Check the independently specified fixture, data shapes and probabilities, deterministic seed replay, exact population expectations, and oracle isolation. A changed seed should change sampled rows without changing fixed configured expectations. Finite samples need not reproduce oracle decimals or signs. Validate the serialized output and verify that the HTML presents matched quantities and correct units.

## Handoff

Update `PROJECT_STATUS.md` with exact commands, outcomes, artifacts, remaining failures, and the next stage. Record actual dependency choices in `DECISIONS.md` and synchronize implemented commands in `README.md`. State which Stage 1 gate is verified and which later requirements remain unfinished. Continue independent work around a concrete external blocker; never claim the complete project exists after this first slice.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

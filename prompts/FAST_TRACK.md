# Fast-track prompt: deliver the official minimum first

Build a complete, honest **official-minimum demonstration** of CounterCheck now. This prompt intentionally prioritizes a smaller deliverable than the full abstract. Preserve all larger requirements in the project tracker and label them unfinished; do not describe this fast-track outcome as full reproduction of the submitted plan.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, and `docs/01_REQUIREMENTS.md`. Read the relevant portions of `docs/02_ARCHITECTURE.md`, `docs/03_STATISTICAL_SPEC.md`, `docs/04_DATA_CONTRACTS.md`, `docs/06_TESTING_AND_EVALUATION.md`, and `docs/08_DEMO_RUNBOOK.md`. Inspect existing work and preserve it. Use the canonical fixture rather than inventing a second demonstration.

## Build the smaller complete product

Make the local Python environment, strict configuration, synthetic generator, separate oracle, IPW and DR with a simple leakage-safe reward-model path, naive comparison, structured artifacts, and HTML verdict work end to end. Keep target/reference populations and units explicit. Use the existing CLI contract:

```bash
countercheck simulate --config configs/simpson.yaml --output artifacts/simpson
countercheck evaluate --input artifacts/simpson --config configs/simpson.yaml --output artifacts/simpson/evaluation
countercheck report --input artifacts/simpson/evaluation
```

These remain planned commands until implemented. Do not spend the session on optional legacy installation, large OBD downloads, a complex UI, or empty scaffolding. After the scientific path works, add a minimal working Streamlit view if feasible. Use the existing architecture so later stages can extend it.

Show the exact fixture expectations separately from sampled results. Add the specified paired uncertainty when feasible; if inference is not implemented, label that absence and avoid a confidence-based verdict. Do not force a finite sample to match the oracle sign. Unimplemented methods and real-data panels must have honest statuses rather than fake numbers.

## Verify and deliver

Check independent estimator values, valid probabilities, oracle isolation, fold-safe fitting, seeded reproducibility, and the end-to-end saved report. Rehearse the verified synthetic portion of the demo. Preserve measured output and provenance.

Update `PROJECT_STATUS.md` with exact commands/results and a prominent **fast-track scope** section. List unfinished OBD, advanced uncertainty, sensitivity, 100-seed research evaluation, and UI capabilities individually. Record temporary scope decisions in `DECISIONS.md` without deleting the original commitments. Provide working setup/launch commands and artifact paths. Continue until this smaller executable deliverable is complete or a concrete blocker remains; do not stop after a plan or request routine confirmation.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

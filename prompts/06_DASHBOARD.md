# Stage 6 prompt: build the local dashboard and exports

Implement Stage 6 of CounterCheck on top of the actual verified pipeline. Build a usable local Streamlit experience and self-contained reports. Do not construct an attractive interface with invented metrics, disconnected controls, or unimplemented computations behind it.

## Read and inspect

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, and applicable nested `AGENTS.md` files, especially under `app/`. Read `docs/02_ARCHITECTURE.md`, `docs/04_DATA_CONTRACTS.md`, `docs/07_UI_AND_VERDICT_SPEC.md`, and `docs/08_DEMO_RUNBOOK.md`. Refer to `docs/03_STATISTICAL_SPEC.md` whenever a numerical or inference label needs interpretation. Inspect actual run records and available pipeline APIs before wiring controls.

## Implement

Make this planned interface work:

```bash
python -m streamlit run app/streamlit_app.py
```

Open on the canonical Simpson demonstration. Explain the naive comparison, the matched-population policy effect, overlap, uncertainty, and supported sensitivity in plain language. Separate exact expected truth, sampled estimates, and real empirical references. Keep all scientific calculations in the Python pipeline rather than duplicating them in widget code.

Implement validated controls, explicit run-on-click behavior, progress/error states, bounded local computations, and caching keyed by the complete effective configuration and relevant code/data/policy identity. A changed control must never relabel stale results. Clearly label fresh versus cached runs and disclose the parameters actually used.

Add estimator comparisons, diagnostics, uncertainty panels, binary sensitivity, an OBD artifact viewer, and a readable verdict/no-verdict card. Unavailable data and unsupported methods need honest explanatory states. Do not invent real-data examples to fill an empty panel. Display rates and percentage-point changes correctly; distinguish confidence intervals from sensitivity envelopes.

Export the specified JSON, CSV, self-contained HTML, and figures from the same run record shown in the UI. Keep fonts/styles and demo assets local so prepared demonstrations do not require a network connection. No external deployment or authentication system is needed.

## Verify

Exercise a valid small run, invalid configuration, stale-control change, cache hit, no-verdict case, missing OBD data, and unsupported sensitivity. Check keyboard operation and readable labels. Compare visible numbers/units and exported artifacts against the serialized run. Rehearse the verified portion of `docs/08_DEMO_RUNBOOK.md`; use correctly labeled cached artifacts only when necessary. Record actual launch behavior and failures, not hypothetical screenshots.

## Handoff

Update `PROJECT_STATUS.md` with the launch command, tested flows, actual artifacts, limitations, and next gate. Synchronize implemented instructions in `README.md` and the runbook. Record any contract change in `DECISIONS.md`. Continue fixing substantive problems until the interface and exports reflect the pipeline faithfully.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

# Streamlit application guidance

Read `docs/07_UI_AND_VERDICT_SPEC.md`. The UI renders validated run records and calls the public experiment service. It does not implement a second copy of estimator formulas. Show result provenance, intervals and their assumptions, source populations, units, and unavailable states clearly.

Use Run buttons, configuration-aware caching, progress, and stale-result labels. Keep the synthetic demo usable without real data or network access after dependencies are installed. Do not add login, a hosted backend, or LLM calls. Test UI numbers against the saved result and check keyboard/contrast basics.

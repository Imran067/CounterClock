# Scientific package guidance

Read the root instructions and `docs/03_STATISTICAL_SPEC.md` before changing methods. Keep pure estimator functions independent of IO, Streamlit, and the simulator oracle. Validate inputs, preserve float64 reductions, and return explicit availability statuses. Predictions must be out of fold; policies must be frozen before evaluation. The observed-logger reference mode and fixed-policy reference mode are different contracts.

When changing a formula, update its derivation/source, independent fixture or property checks, and result metadata. Never change a fixture's expected value just to make the implementation pass. Preserve old experiment records and increment method/schema versions when semantics change.

No `obp` import belongs in the core package. The optional legacy exporter runs outside this environment. No external service is needed to compute the core results.

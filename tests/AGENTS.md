# Test guidance

Use the fixtures as independent analytical expectations, not as implementation-generated golden outputs. Focus on numerical correctness, estimator assumptions, leakage, pairing, invalid inputs, provenance, and truthful reports. Do not test that implementation details merely reproduce themselves.

Separate unit tests, small deterministic integration tests, optional OBP compatibility tests, and expensive statistical studies. A missing optional dependency/data source should be explicitly skipped with its reason; a required failed numerical test must fail. Avoid flaky single-seed assertions about statistical superiority. Preserve all seeds in coverage experiments.

Test all negative/unavailable states in the UI/report contract. Do not lower a scientific tolerance or remove a failing case without a documented reason grounded in the specification.

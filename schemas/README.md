# Persisted contracts

- [run-result.schema.json](run-result.schema.json) defines one serialized result, including unavailable states, explicit estimands, estimator outputs, diagnostics, separate benchmark and sensitivity objects, and a verdict.
- [feedback-metadata.schema.json](feedback-metadata.schema.json) defines a processed observed-feedback manifest. Large matrices live in Parquet or another declared numerical format, not in this JSON metadata.

Both use JSON Schema Draft 2020-12 and local `$defs` references only. The schema URNs identify this project contract; they are not network endpoints. Validate actual generated outputs with a conforming validator, using format checks where relevant.

The delivered schema does not mean an application run has happened. No fake completed result is bundled. Implement additional Python checks for row lengths, row uniqueness, matrix dimensions and row sums, action/position alignment, monotone interval endpoints, count consistency, policy/reference semantics, numerical finiteness, and information boundaries. A JSON document can satisfy structural constraints while still being scientifically wrong.

Unavailable numbers are `null` with explicit statuses and reasons/limitations. Do not serialize NaN or infinity. A result may be `partial`, `blocked`, or `failed`; a missing OBD input still gets a useful failure manifest without invented values or a successful real-data label. When essential dataset facts are unknown, preserve them as null in a blocked/failed run record and explain them in `errors`; completed records require the real action count and mapping hash. The separate observed-feedback metadata contract stays strict and is not created when ingestion failed.

The initial primary estimator is DR. Changing it requires an explicit methodological decision and any corresponding schema update; it must not happen automatically after viewing benchmark truth. Keep versioned readers/migrations for incompatible changes.

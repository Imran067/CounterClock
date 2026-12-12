# Architecture and implementation boundaries

This document specifies the application Codex must build. The delivered folder currently supplies instructions, contracts, fixtures, and environment metadata; modules listed below are implementation targets unless already present and verified in `PROJECT_STATUS.md`.

## 1. Design

Use one Python package with a CLI and a Streamlit presentation layer. All calculations must be available without launching the UI. Run generation, scoring, evaluation, and rendering as separate operations so experiments can be reproduced and inspected.

```mermaid
flowchart TD
    Config["Validated configuration"] --> Data["Simulator or OBD adapter"]
    Data --> Logs["Observed feedback"]
    Data --> Oracle["Evaluator-only reference"]
    Logs --> Fit["Cross-fitted reward models"]
    Logs --> Scores["Policy scores and diagnostics"]
    Fit --> Scores
    Scores --> Inference["Estimates, intervals, sensitivity"]
    Inference --> Evaluate["Evaluation and provenance"]
    Oracle --> Evaluate
    Evaluate --> Record["Validated run record"]
    Record --> Report["HTML, CSV, plots"]
    Record --> UI["Streamlit viewer"]
```

The oracle lane never connects to reward fitting, target-policy construction, threshold tuning, or estimator selection. Real-data opposite-arm outcomes are validation evidence, not extra labels for the logged-arm learner.

## 2. Package structure to implement

| Path | Responsibility |
| --- | --- |
| `src/countercheck/config.py` | Pydantic configuration models, unknown-key rejection, defaults, and fully expanded config export. |
| `src/countercheck/contracts.py` | Observed feedback, policy provider, score table, estimate, interval, benchmark, sensitivity, and run-result types. |
| `src/countercheck/randomness.py` | Reproducible independent RNG streams derived from recorded seeds. |
| `src/countercheck/data/synthetic.py` | Observed-data generation; returns separate evaluator oracle objects. |
| `src/countercheck/data/obd.py` | Local OBD loading, identity, shared action map, positions, cohorts, row caps. |
| `src/countercheck/data/io.py` | Safe CSV/Parquet/JSON persistence and source manifests. |
| `src/countercheck/policies.py` | Fixed two-action policies, exact uniform policy, compact frozen BTS table, batched probability queries. |
| `src/countercheck/models.py` | Train-fold preprocessing, pooled reward models, sparse/constant-label fallbacks. |
| `src/countercheck/crossfit.py` | Fold construction, group integrity, fitting and held-out scoring, fold manifest. |
| `src/countercheck/estimators.py` | Pure DM/IPW/SNIPW/DR/Switch-DR/replay calculations. |
| `src/countercheck/diagnostics.py` | Support assessment, weight concentration, sample/reward diagnostics, flags. |
| `src/countercheck/uncertainty.py` | Paired bootstrap and supported formal bound. |
| `src/countercheck/sensitivity.py` | Binary empirical box-MSM bounds, calibration diagnostics, tipping-point semantics. |
| `src/countercheck/evaluation.py` | Oracle/reference joins, accuracy metrics, coverage study, seed-level tables. |
| `src/countercheck/experiments.py` | End-to-end orchestration, stress grids, run identity, caching. |
| `src/countercheck/verdict.py` | Prespecified estimator and transparent decision rules. |
| `src/countercheck/reporting.py` | Structured result, self-contained HTML, CSV, local plots. |
| `src/countercheck/cli.py` | Typer commands with actionable failures and meaningful exit codes. |
| `app/streamlit_app.py` | Controls and result presentation through the public application service. |
| `scripts/export_bts_policy.py` | Optional isolated legacy-environment exporter; never imported by core runtime. |

Group or split files when it improves clarity, while preserving these responsibilities and the dependency direction. Keep notebooks optional and never make them the only implementation of a method.

## 3. Public computation interfaces

Use the following intent; exact signatures may be improved with a recorded decision.

```python
generate_synthetic(config) -> tuple[ObservedFeedback, OracleBundle]
load_obd(config) -> OBDInputs
cross_fit(feedback, policies, model_config) -> ScoreTable
estimate(score_table, estimator_config) -> list[EstimatorResult]
bootstrap(score_table, inference_config) -> list[IntervalResult]
binary_sensitivity(observed_feedback, policies, config) -> SensitivityResult
evaluate(estimated_results, evaluator_reference) -> EvaluationSummary
make_verdict(results, diagnostics, rules) -> Verdict
write_report(run_result, destination) -> ArtifactManifest
```

`ObservedFeedback` contains only learner-visible data. `OracleBundle` is stored separately and cannot be accepted by the estimator or cross-fit signatures. The orchestrator must call estimation before joining evaluator-only data. Reading a precomputed oracle to choose an estimator or to fix a failed run violates the contract.

For large data, policies expose probabilities in batches. Scoring reduces the `batch x actions` prediction matrix immediately into factual predictions and policy-weighted expectations. Save an O(N) score table for bootstrap, not an O(N x K x positions) tensor. A frozen context-free BTS table is O(K x positions) and can be reused safely only with its recorded mapping and prior.

## 4. Command contract

The installed console command is `countercheck`. Add the actual entry point in Stage 1. All commands support `--help`; configuration errors and failed scientific input validation must return nonzero.

| Command | Inputs and outputs |
| --- | --- |
| `countercheck simulate --config CONFIG --output DIR` | Generate observed before/after data, separate oracle data, and a manifest. No estimator run is implied. |
| `countercheck evaluate --input DIR --config CONFIG --output DIR` | Fit/score only allowed feedback, estimate values and uplift, compute diagnostics/inference, then join reference data and save `run.json` plus comparisons. |
| `countercheck report --input DIR` | Read an existing run result and render `verdict.html` and figures in its directory; do not refit or change numerical results. |
| `countercheck benchmark --config CONFIG --output DIR` | Execute a fixed seed/scenario grid; save all attempts, seed-level metrics, aggregate CSV/JSON, and plots. |
| `countercheck obd --config CONFIG --output DIR` | Read local real data and optional policy artifact, evaluate requested directions, save a manifest even for missing/invalid inputs, return nonzero for an unsuccessful required run. |

Paths in a config resolve relative to the project root recorded by the CLI, never relative to an unpredictable current directory inside a subprocess. User CLI overrides take precedence over YAML values, and the effective merged config is saved. Reject unknown overrides. A destination with another configuration's run must require `--overwrite` or a distinct run directory; never silently overwrite evidence.

Do not auto-download full OBD during `evaluate`, `obd`, or UI rendering. A separate explicitly invoked setup command can be added with a source URL, size/provenance checks, and a clear destination.

## 5. Output layout

For a synthetic generation run:

```text
artifacts/simpson/
  manifest.json
  config.resolved.json
  logged_before.parquet
  observed_after.parquet
  oracle/expected_values.json
  oracle/latent_diagnostics.parquet
  evaluation/
    run.json
    comparison.csv
    scores.parquet
    fold_manifest.json
    verdict.html
    figures/
```

`oracle/latent_diagnostics.parquet` is optional for small diagnostics and must never be loaded by learners. The `scores.parquet` file contains allowed observations and derived out-of-fold scores; its schema excludes latent truth. If storage is constrained, it may be omitted after reproducible reduction, with that choice in the manifest. The oracle JSON must include the exact population expectations, distinct from sample-conditional expectations.

OBD runs use `artifacts/obd/random_to_bts/run.json` and `artifacts/obd/bts_to_random/run.json`, with their own reports and figures. The parent `artifacts/obd/manifest.json` indexes each direction and its completed/partial/blocked/failed state. One run record describes one target and estimand, never both directions at once. Missing input can produce a blocked per-direction record with unknown dataset facts left null.

Benchmark runs add `runs.csv`, `metrics.csv`, `summary.json`, `failures.json`, and `figures/`. An artifact manifest records file paths, sizes, hashes, and producing code/config identity. Reports render from these outputs; no repeated statistical calculation hidden in Jinja/UI templates.

## 6. Reproducibility and resource use

Every run records schema version, seed streams, source file identities, normalized configuration, dependency versions, code revision or source hash, platform, start/end time with timezone, elapsed time, row counts, action mapping hash, model/fold settings, and inference settings. Cache keys include all parameters that affect results plus code/data identity. A cache hit must display the original run time and seed.

Use small defaults: two seeds and 50 bootstrap repetitions for a smoke run; one useful demonstration with 500 bootstrap repetitions; 100 independent seeds for final studies. These are workload settings, not measured runtime promises. Save progress per seed. Let a long benchmark resume completed matching runs without resampling or dropping failures. Avoid nested BLAS/model/job parallelism that multiplies memory use; expose a single default worker and conservative thread caps.

## 7. Dependencies

The supplied `pyproject.toml` contains starting ranges. Codex must resolve them on the actual platform and create a real lock; report any required changes. Native estimates must not import `obp`. Keep optional plotting/UI dependencies out of numerical import paths where practical. Use a simple reward model if LightGBM cannot load, record the fallback, and keep the scientific test path runnable.

The legacy helper may export a portable probability artifact even when the full legacy application is not installed in the main environment. Validate that artifact as untrusted numerical input. An import success is not proof that the target-policy mapping is correct.

## 8. Error handling

Use typed error categories: invalid configuration, invalid input, unsupported analysis, missing data, missing policy artifact, dependency unavailable, and computation failed. Preserve the cause and a concrete remedy. Do not swallow errors into a success-looking empty chart. UI errors must show the run ID and allow the user to change settings or return to a previous verified result.

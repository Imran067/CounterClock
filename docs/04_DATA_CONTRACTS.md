# Data, estimand, and result contracts

The JSON Schemas in `schemas/` specify persisted minimum structure. Python contracts must enforce additional numerical and cross-field invariants; JSON Schema alone cannot validate causal identification, matrix row sums, or consistent action mappings. The fixture files are analytical test inputs, not production run records.

## 1. Observed feedback

One row represents one logged action-reward observation in a declared population. For OBD, the initial implementation fixes a single normalized recommendation position; it does not treat an entire slate as one independent action.

| Field | Shape/type | Rules |
| --- | --- | --- |
| `row_id` | N distinct strings | Stable identity assigned before filtering or sorting. |
| `context` | N x D table | Only observed pre-action features; names and data types in the manifest. |
| `action` | N integers | In `[0,K)` under the shared canonical map. |
| `reward` | N float64 values | Finite in `[0,1]`; main click examples are binary. |
| `pscore` | N float64 values | Probability of the factual action conditional on observed logging context/history; finite in `(0,1]`. |
| `timestamp` | N optional timestamp values | Preserve raw source semantics; document parsing and timezone/unknown timezone. |
| `position` | N optional integers | Globally normalized position index, consistent with policy table. |
| `cluster_id` | N optional strings | Genuine known cluster only; never invent user identity from timestamp. |
| `fold_id` | N optional integers | Added by the cross-fitting service and persisted. |
| `behavior_policy` | metadata or row field | Source identity, not a reward-model feature. |

`pscore_source` is one of `known_logged`, `nominal_observed`, `estimated`, or `oracle_diagnostic`. The last is restricted to an explicitly separate diagnostic run. In confounding experiments, nominal observed probability is `P(A|X)`, which is not the oracle `P(A|X,U)`.

Support cannot be certified by checking factual propensities alone. Store `support_assessment` as `verified`, `partial`, `unknown`, or `violated`, with the basis of the check. Synthetic generation can enumerate the finite context/action universe. OBD often supplies only factual propensities and metadata, so limits of the assessment must remain visible.

## 2. Policies and reference modes

Target probability providers produce `batch_size x K` arrays conditional on each row's observed context and chosen position. Each row must be finite, nonnegative, and sum to one within an explicit tolerance. Deterministic policies are allowed when support holds. Store `policy_id`, source, parameters, complete action-map hash, position semantics, and fitting/freeze provenance.

Two reference modes are supported:

- **`fixed_policy`:** synthetic target and reference are frozen functions of observed context. Estimate both values on the same logged rows and form the paired difference.
- **`observed_logger`:** OBD compares the target OPE value with the empirical mean of the source logging arm. For DR, the paired difference contribution is `target_DR_score - observed_reward`. This avoids pretending a full BTS behavior distribution is available when only factual propensities are logged. It estimates improvement over the observed logging regime on the eligible source population and time window, subject to the stated assumptions.

The opposite OBD arm used for target validation is a separate **benchmark reference**, not the policy reference in the uplift formula. Use distinct fields for these roles. If a reconstructed BTS target differs from the actual reference arm's policy, mark the benchmark approximate and explain the mismatch.

## 3. Score table and cross-fitting

Save at most O(N) scalar columns for ordinary estimation and inference:

| Column | Meaning |
| --- | --- |
| `row_id`, `fold_id`, optional `cluster_id` | Alignment and resampling identity. |
| `reward`, `pscore` | Original allowed factual feedback. |
| `target_prob_factual` | Target probability for the logged action. |
| `reference_prob_factual` | Present for fixed-policy reference mode. |
| `q_factual` | Held-out reward prediction for the factual action. |
| `q_target` | Sum of candidate-action predictions under target probabilities. |
| `q_reference` | Same reduction for fixed-policy reference mode. |
| `target_weight`, optional `reference_weight` | Factual policy probabilities divided by provided propensity. `reference_weight` is absent in observed-logger mode, whose reference is the observed reward. |
| named estimator scores | Derived scores where a mean representation exists. SNIPW keeps numerator and denominator separately. |

Do not copy simulator hidden state, potential outcomes, oracle conditional means, true policy values, or held-out target-arm rewards into this table. Fold metadata includes training/scoring row IDs or reproducible hashes and preprocessing/model choices. Full candidate-action predictions may exist only in bounded temporary batches.

## 4. Separate oracle bundle

`oracle/expected_values.json` records the finite simulator state space, population probabilities, exact policy values, reference value, uplift, before/after expectation, and ordered decomposition where the before logger equals the fixed reference. For other stress settings, the matched naive/decomposition fields are unavailable with an explanation; the policy value and uplift oracle remain available. Include whether values are population or sample conditional. The hidden-state diagnostic file contains true factual propensities only for validation of the confounding experiment.

For the uniform replay preset, the deterministic target's replay value can be available while the stochastic reference's replay value and replay uplift remain null. Other supported estimators still produce the paired comparison. Availability is quantity-specific; do not fabricate a replay reference to fill the result table.

An `OracleBundle` must not subclass the learner feedback object or quietly merge its fields with it. Tests must verify that the evaluation orchestrator can complete estimation without opening oracle files. Evaluation joins the separate truth only after all models, estimators, thresholds, and intervals are fixed.

## 5. Run result

Implement `schemas/run-result.schema.json` as the persisted contract. Required top-level groups:

| Group | Required content |
| --- | --- |
| `schema_version`, `run_id`, `status` | Versioned identity; `completed`, `partial`, `blocked`, or `failed`. |
| `provenance` | Created time, configuration/code/data hashes, dependency/platform information, declared seeds, actual row counts. |
| `dataset` | `synthetic` or `obd`, source name, source status, exact cohort, action universe, position and propensity source. |
| `estimand` | Reward unit, target policy, policy-reference mode, source population/time window, and metric `policy_uplift`. |
| `estimates` | Every method's target value, reference value, uplift, uncertainty, status, and limitations; null for unavailable numbers. |
| `diagnostics` | Target and fixed-reference weight checks as applicable, support assessment, warnings, and declared thresholds. |
| `benchmark` | `synthetic_population_oracle`, `synthetic_sample_oracle`, `empirical_on_policy`, or `unavailable`; separate values, uncertainty, mismatch notes. |
| `naive` | Before/after gap with its population and period labels; avoid implying it estimates the same quantity without adjustment. |
| `sensitivity` | Supported mode, normalized estimator name, Lambda grid, bounds, scope, tipping-point status, no implicit confidence level. |
| `verdict` | Preregistered method, interval direction, qualified overall status, reasons, and assumptions. |
| `artifacts` | Relative paths and optional hashes to rendered outputs. |

For blocked or failed imports, `dataset.n_actions` and `action_map_sha256` may be null when unknown; completed runs must contain the real action count and valid mapping hash. A blocked import creates no fake observed-feedback metadata file. Use `null`, explicit status, and a reason for unavailable data. Never use NaN, Infinity, numeric zero, an empty string, or an empty chart as a missing-result substitute. JSON export must use strict finite serialization. Keep raw numerical estimates even when outside the theoretical probability range; such excursions can happen for weighted estimators.

## 6. Interval contract

Every interval has: `kind`, `target_quantity`, `confidence_level` (only when appropriate), `lower`, `upper`, `status`, `resampling_unit`, `n_replicates`, `n_valid_replicates`, `nuisance_mode`, `conditional_on_policy_artifact`, and `limitations`. A sensitivity envelope has its own structure with Lambda and objective name; it does not use `confidence_level` unless a separately derived sampling adjustment exists.

## 7. Configuration contract

YAML files are complete examples; do not rely on an undocumented inheritance/merge feature. `schema_version: '1.0'` selects the initial config version. Simulation, model, estimator, inference, diagnostics, sensitivity, benchmark, OBD, and resources blocks have explicit typed fields. Config validation must reject unused parameters or explain when a block is inapplicable.

Document any added knob in the simulator/model methods. Seeds identify separate random streams. An array of seeds in `benchmark` is a preregistered workload, not a command to search until the desired result appears.

Paths resolve from the repository root. Generated data/artifacts are excluded from Git; small test fixtures remain tracked. `configs/README.md` gives the intended scenarios and units.

## 8. Validation and migrations

Validate at ingest, after probability construction, after cross-fitting, before inference, and before serialization. Include field/row context in errors without exposing unnecessary raw data. A schema change increments the version and provides an explicit reader/migration path or a clear unsupported-version error. Never silently reinterpret an old result's field as a new estimand.

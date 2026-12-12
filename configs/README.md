# Experiment configurations

These are initial implementation contracts. Codex must implement strict typed parsing and all declared semantics before using them. The delivered YAML files are not proof that experiments have run. Every file is self-contained; no implicit YAML inheritance is needed.

| File | Purpose |
| --- | --- |
| [smoke.yaml](smoke.yaml) | 2,000 rows per period, two folds, 50 bootstrap replicates, two seeds; fast pipeline checks only. |
| [simpson.yaml](simpson.yaml) | Main before/after counterexample with 20,000 rows per period and 500 bootstrap replicates. |
| [overlap.yaml](overlap.yaml) | Context-dependent logger with poor overlap; same fixed target/reference policies for OPE. |
| [misspecified.yaml](misspecified.yaml) | Reward learner omits context under a context-dependent logger; compare with a full-feature model on identical data. |
| [confounding.yaml](confounding.yaml) | Hidden variable affects both actions and rewards; learner sees marginal nominal propensities. |
| [rare_rewards.yaml](rare_rewards.yaml) | Base reward probabilities scaled by 0.1 before other logit effects. |
| [replay.yaml](replay.yaml) | Uniform two-action logger and deterministic target, where basic replay is valid. |
| [drift.yaml](drift.yaml) | After-period log-odds reward shift in addition to the population change. |
| [coverage.yaml](coverage.yaml) | A declared 100-seed study across seven scenario files; it is substantially larger than the demo. |
| [obd.yaml](obd.yaml) | Both real-data directions for campaign `all`, normalized position 0, up to 100,000 eligible rows per arm. |

## Semantics to implement

- `simulation.q_base` is indexed `[observed_segment][action]`: light/heavy rows and A0/A1 columns.
- Multiply it by `reward_scale`, require the resulting entries to be strictly in `(0,1)`, then apply the logit drift and hidden-outcome effects in the statistical specification.
- `logger_action1_probability` is the base probability inside the logger's logit formula; its default is 0.2. `overlap_strength` and `hidden_assignment_strength` modify that logger. `reference_action1_probability` and `target_action1_probability` define the observable policies being compared and may differ from the logger.
- Nominal propensities marginalize the hidden state exactly in the simulator. Oracle conditional propensities are never substituted in the headline run.
- `feature_set: context_and_action` must provide enough representation to model the simple segment/action reward table correctly when a well-specified baseline is intended. A logistic fallback needs segment-action interactions or an equivalent saturated cell representation. `action_only` is the intentional misspecification preset. Its logger has `overlap_strength=2` so selection on context makes the omission consequential; pair it with a full-feature learner on the same generated rows for attribution. With a context-independent logger and constant policies, omitting context alone need not bias policy value.
- `family` is the actual fitted family. `fallback_family` is used only for a documented unavailable-model condition. A single-class training fold uses its separately specified smoothed constant predictor.
- `n_estimators`/`max_depth` apply to LightGBM; `max_iter` applies to logistic fitting. Validate them and record which are applicable rather than silently treating them as controls for the wrong model.
- `reference_kind: observed_logger` belongs to the real-data protocol. It estimates target value minus the factual source-arm mean, not a reconstructed full behavior policy.
- Standard before/after comparison and the fixed-policy decomposition are available only when the before logger equals the declared reference policy. If the stress settings break that equality, mark the naive comparison unavailable unless a separate reference-policy sample is explicitly generated and labeled. Do not subtract one baseline and interpret it as another.
- `benchmark.seeds` fixes the seed list. `benchmark.scenario_files` loads full scenario configs, then replaces the per-run seed; it does not recursively invoke each scenario's benchmark block. Preserve all attempted seeds. The outer study inference settings, if overridden by CLI, must be applied explicitly and saved per run.
- `sensitivity.direction: auto_from_nominal` uses the sign of this module's nominal normalized uplift to choose improvement/harm display. It must not consult oracle truth or silently use the DR sign. Zero at nominal means no directional claim. Record the chosen direction.
- `time_blocks` bootstraps resample observed time blocks within the declared cohort; the initial OBD block duration is 6 hours with at least 20 observed blocks required. These are design choices, not a guarantee of valid dependence modeling. Too few blocks means interval unavailable, not an implicit IID fallback.
- OBD common window and half-time split are set before outcome inspection. Capped rows are sampled reproducibly within the same common window, not taken from unmatched file prefixes.
- `policy_match_tolerance_absolute` is an initial engineering diagnostic, not a statistical equivalence test. Report actual discrepancies and reconstruction stability as well as the flag.
- Diagnostic thresholds are heuristics. A threshold failure suppresses a trusted verdict; it does not prove that the true policy effect is zero.

All paths resolve from the repository root. Defaults for model threads/jobs are conservative. Measure actual runtime and memory before increasing row counts, folds, bootstrap counts, policy simulations, or seed grids. Data downloads are disabled by default and are not part of rendering the UI.

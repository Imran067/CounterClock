# Limitations, failure handling, and claim boundaries

This document describes concrete implementation risks for CounterCheck. It complements the exact methods in [03_STATISTICAL_SPEC.md](03_STATISTICAL_SPEC.md) and the data protocol in [05_OBD_PROTOCOL.md](05_OBD_PROTOCOL.md). It is a build contract; its mitigations become verified only when implementation evidence exists.

## 1. What completion means

The organizer permits a standard OPE method plus a concrete before/after counterexample on public or synthetic data. The team's abstract additionally commits to real OBD comparisons, several estimators, uncertainty checks, and sensitivity analysis. Therefore a successful synthetic demo can meet the organizer's minimum scope while leaving abstract commitments unfinished. Keep those two statuses separate. [Sources S1-S2](10_SOURCES_AND_VERIFICATION.md#supplied-project-sources)

The kit itself is specifications and scaffolding. A dependency file is not a resolved environment, a test plan is not a passed test suite, and a fixture is not an experimental result. Use [PROJECT_STATUS.md](../PROJECT_STATUS.md) to record implemented, tested, blocked, and not-started work with commands and evidence.

## 2. Statistical risks and required behavior

| Risk | How to detect it | Required behavior | Evidence needed to retire the risk for a run |
| --- | --- | --- | --- |
| Mismatched estimands | A policy value is compared with a before/after gap, or populations/windows differ. | Store value and uplift separately; display the population, reference kind, reward unit, and window. | Result schema and report show consistent definitions; exact scenario checks pass. |
| Weak overlap or absent support | Large weights, concentrated weight shares, low ESS, or known zero support. | Keep raw estimates and diagnostics. Abstain when configured validity gates fail. Do not repair a zero propensity with epsilon. | Support validation and weight diagnostics accompany every estimator result. |
| Reward-model leakage | A held-out outcome, oracle value, hidden state, or target-arm reward reaches model fitting or method selection. | Separate learner and evaluator interfaces. Fit preprocessing within training folds. Fix DR as primary before scoring. | Fold/cluster sentinel tests and interface review. |
| Model misspecification | DM and DR disagree materially; held-out probability quality is poor. | Report comparisons, use known-propensity stress tests, and keep the selected method fixed. | Synthetic misspecification experiments with actual bias/RMSE, including failures. |
| Sparse positive rewards | Few clicks, one-class training folds, many degenerate bootstrap draws. | Use a training-fold-only constant-model fallback; expose click counts; mark intervals unavailable when necessary. | Actual sample counts, fallback counts, valid-replicate counts, and interval status. |
| Dependence ignored by resampling | Related impressions/users cross folds, or ordered data are treated as proven IID. | Preserve known groups; record the resampling unit. Label block/IID assumptions explicitly. | Fold manifest, group audit where possible, and a documented dependence sensitivity check. |
| Fixed-nuisance bootstrap overclaim | UI presents a bootstrap with frozen fitted predictions as universally valid inference. | Name the mode and conditioning. Assess coverage over fresh synthetic data sets. | Coverage, width, failure rate, and Monte Carlo uncertainty for each scenario. |
| Invalid lower confidence guarantee | Unknown/confounded propensities, adaptive policy selection, invalid independence, or cap chosen from the same data without correction. | Disable the formal guarantee or implement the separately justified protocol. Keep approximate intervals available under their real names. | Assumption status, chosen cap/pilot split, theorem-specific tests, and simulation evidence. |
| Mixing value and uplift bounds | A target lower bound is reduced by an uncertain baseline point estimate. | Use the specified conservative two-bound uplift construction or return unavailable. | Both bounds, confidence allocation, and reference definition in the result. |
| Real-reference uncertainty ignored | OBD arm mean is labeled exact truth or real subsample agreement is labeled certified coverage. | Use observed on-policy reference; report its uncertainty separately. | Reference counts/intervals and correctly named evaluation metrics. |
| Hidden-confounder baseline confusion | The observed confounded logger's mean is substituted for a specified marginal intervention policy. | Synthetic experiments use their frozen explicit reference policy. OBD uses the separately named observed-logger baseline described below. | Distinct `reference_kind` and policy identity fields. |

The importance-weight and estimator risks follow the OPE literature; the project's detection thresholds and handling rules are engineering decisions. See [method references M1-M6](10_SOURCES_AND_VERIFICATION.md#methods) and [data references D1-D7](10_SOURCES_AND_VERIFICATION.md#data-and-library-compatibility).

### OBD baseline distinction

For primary real-data uplift, subtract the factual behavior-arm mean from the target OPE estimate on the same source rows. For DR this is `mean(z_target - reward)`, with shared resampling. Name the reference `observed_logger`. The opposite concurrent arm is a separate target-validation reference. Do not require a full BTS logging distribution to compute the factual baseline, and do not silently replace that baseline with a reconstructed frozen BTS policy.

The distinction is deliberate: synthetic hidden-confounder studies compare specified intervention policies, whereas the OBD comparison describes the candidate versus the logged operating policy over its declared source window. Their interpretations must remain visible in output.

## 3. Sensitivity analysis boundaries

The first implementation is **binary synthetic empirical box-MSM sensitivity**. Its globally normalized value/uplift objective uses one shared vector of uncertain inverse propensities. At `Lambda=1`, it equals its own nominal normalized estimator. It does not generally equal DR or ordinary target-normalized SNIPW. [Method reference M5](10_SOURCES_AND_VERIFICATION.md#methods)

| Potential failure | Required handling |
| --- | --- |
| Applying the binary solver to OBD's multi-action recommendation problem | Return `not_supported`; preserve the ordinary OBD OPE results. |
| Labeling an empirical sensitivity envelope a confidence interval | Label it as a sensitivity envelope and describe sampling uncertainty separately. |
| Treating every box-weight choice as a coherent calibrated latent population | Describe the box as an outer uncertainty model; avoid a sharp-identification claim. |
| Equating a simulator coefficient with the true marginal odds bound | Enumerate every positive-probability latent state and calculate the actual calibrated Lambda. |
| Treating empirical envelope containment of population truth as automatic | Test optimizer containment of the empirical oracle-weight objective, then separately evaluate population behavior over fresh simulations. |
| Reporting an exact tipping point from a coarse grid | Report the crossing bracket; if none occurs, report `>Lambda_max`. |
| Subtracting independently optimized value envelopes and calling it the shared-weight result | Use the specified paired uplift objective and an independent corner-enumeration test. |

The original Tan reference provides historical motivation. The implementable normalization and optimization contract here is based on the explicitly reviewed Kallus-Zhou formulation and the project's algebraic specialization; do not cite Tan as verification of unreviewed multi-action code. [M5-M6](10_SOURCES_AND_VERIFICATION.md#methods)

## 4. Engineering and demonstration risks

| Risk | Practical fallback | Completion consequence |
| --- | --- | --- |
| Legacy OBP fails to resolve on the local machine | Keep native Python 3.12 core working; isolate Python 3.10/OBP attempts and preserve resolver logs. | OBP parity/export remains blocked until tested; core stages can continue. |
| LightGBM cannot install or produces an unusable fold | Use the documented simpler probability model/constant-fold fallback with the same out-of-fold contract. | Mark the backend actually used; do not claim LightGBM evidence. |
| OBD unavailable | Save a blocked per-direction run with null unknown metadata; show the synthetic demo and exact expected local layout/source links. | Real-data milestones remain visibly incomplete; rendering does not trigger downloads or legacy imports. |
| BTS table unavailable or fails probability/mapping checks | Allow BTS-to-Random if its required local files exist; disable Random-to-BTS and preserve separate direction records. | Use top-level `blocked`/`failed` with detail code `missing_policy_artifact`/`invalid_data`; no substitute fake numbers. |
| Frozen BTS table differs from logged propensities | Quantify discrepancy and Monte Carlo stability. | Treat opposite-arm validation as approximate; surface `policy_mismatch`. |
| Full-data run exceeds laptop memory/time | Use chunked ingestion/prediction and explicit reproducible caps. Keep complete counts and sample designation. | A capped run is not a full-data run; record unfinished scale commitments. |
| Repeated UI interaction launches expensive experiments | Cache results by full configuration/data/model hashes; make long runs explicit. | Dashboard must remain usable with small synthetic data. |
| Cache becomes stale | Include config, source, version, feature, fold, policy, and seed identities in cache keys. | Invalidate and recompute affected results; never silently reuse them. |
| A session ends before work is complete | Update status, decisions, and next runnable command at each stage. | Resume from evidence without declaring the whole project finished. |
| A live demo lacks network access | Prepare a locally reproducible synthetic preset and verified saved artifacts. | Cached reports must display their original provenance and actual run status. |

The isolation strategy responds to observed differences between published OBP metadata and its repository declarations. It is not a claim that a particular legacy solve has succeeded. Source and API URLs were checked on 2026-12-12 and may change. [D5-D7](10_SOURCES_AND_VERIFICATION.md#data-and-library-compatibility)

## 5. Claims permitted by evidence

Report exact hand-calculated scenario values as fixture expectations. Report measured timing only with sample size, hardware, dependency versions, and mode. Report coverage only with a complete seed list, eligible/failed counts, and an oracle definition. Report an improved estimate only for the named scenario and metric; do not turn one favorable seed into a universal ranking of estimators.

Contextual-bandit analysis supports immediate policy-value comparisons under the stated population and identification assumptions. Long-term behavior changes, feedback effects on future contexts, and trading-market impact require additional models and evidence. They are motivation in the abstract, not functionality this build establishes. [S1](10_SOURCES_AND_VERIFICATION.md#supplied-project-sources), [M1](10_SOURCES_AND_VERIFICATION.md#methods)

The archived organizer brief gives competition dates and rules as source context. This kit has not checked subsequent organizer announcements or the team's current eligibility/submission state. Build stages follow acceptance gates; use the organizer's current communication channel if a deadline or submission detail becomes operationally necessary.

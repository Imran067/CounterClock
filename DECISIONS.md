# Design decisions and proposal clarifications

These are explicit engineering choices for the build kit. They do not rewrite the source abstract or claim organizer approval. The user's later instructions can change them; record consequences and update the tests.

| ID | Decision | Reason and effect |
| --- | --- | --- |
| D01 | CounterCheck is the app and project name (updated by D28). | The abstract names CounterCheck. No unrelated app or trading agent is required. |
| D02 | Build a synthetic vertical slice first and preserve the real-data workflow as a required later stage. | Official Problem 3 permits a synthetic dataset; the team's abstract additionally promises OBD. Synthetic success alone does not satisfy all abstract commitments. |
| D03 | Main runtime is Python 3.12; legacy OBP uses an isolated Python 3.10 environment. | The abstract's old-package risk is real. Native estimators keep the application usable while optional OBP parity/reconstruction remains auditable. This is a deliberate change from the proposed all-OBP Python 3.10 stack. The exact compatibility environment must be resolved locally. |
| D04 | Native DM/IPW/SNIPW/DR/Switch-DR are the production core, with independent math tests and optional OBP parity. | The formulas are small enough to audit. This avoids forcing an old numerical stack into the modern dashboard. It is not permission to invent new formulas. |
| D05 | Synthetic oracle and OBD on-policy reference use different labels and error models. | An observed arm mean is an estimate, not a population truth. OBD benchmark uncertainty must be acknowledged. |
| D06 | OBD MVP evaluates one declared recommendation position consistently. | Per-item-position logging propensities are not joint-slate propensities. All-position aggregate evaluation needs explicit weighting, clustering, and support. |
| D07 | BTS target reconstruction is a documented Monte Carlo approximation from a frozen prior when exact probabilities are absent. | A sampled policy table may not exactly reproduce production action probabilities. Cache it, quantify stability, and audit against recorded propensities. |
| D08 | DR is primary before seeing results; diagnostics may return no verdict. | Avoids selecting the most flattering or truth-closest estimate. Switch-DR and SNIPW remain comparative results. |
| D09 | First MSM sensitivity implementation is binary synthetic only, using a named globally normalized objective. | Binary odds-ratio uncertainty and its sort-and-scan solution do not automatically provide an 80-action DR sensitivity interval. Multi-action sensitivity is explicitly unsupported. |
| D10 | Bootstrap modes distinguish fixed cross-fitted predictions from full refitting, and policy contrasts use shared resamples. | Conditional approximation, nuisance fitting, serial dependence, and paired uncertainty must not be conflated. |
| D11 | A constant-cap truncated-IPW empirical-Bernstein lower bound is the initial high-confidence implementation. | Use the verified constant-threshold specialization of Thomas et al. (2015) in the statistical specification: prespecified cap, nonnegative IPW rewards, correct propensities, support, independent observations, and explicit confidence level. It is separate from DR bootstrap intervals; unsupported assumptions suppress the guarantee. |
| D12 | Composition shift and temporal reward drift are separate simulator controls. | Their decomposition is defined by an explicit telescoping order. There is no unique attribution without choosing such an order. |
| D13 | Simulation truth evaluates fixed target/reference policies on a declared population. | The logging policy may depend on a hidden variable in confounding stress tests; it must not silently become the estimand's reference policy. |
| D14 | No React/FastAPI/database/LLM layer is necessary. | Streamlit and an ordinary Python package match the proposed laptop demo and keep effort on statistical correctness. |
| D15 | The original timeline is source context, not the implementation scheduler. | Build by acceptance gates. Confirm any real submission date with the organizer separately before relying on it. |
| D16 | Sensitivity tipping points are grid-bracketed unless a monotone numerical refinement is implemented. | Report a range or `greater_than_grid_max`, not false precision. Sampling uncertainty is separate. |

## Final-kit workflow additions

| ID | Decision | Reason and effect |
| --- | --- | --- |
| D17 | Local Git commits after verified milestones, subject to actual permissions and identity. | Adds explicit checkpoints without remote pushes or unrelated staging. Blocked commits are recorded. |
| D18 | Append-only implementation and experiment journals. | Preserves attempted approaches, failures, measured outcomes, and separate implementation/scientific conclusions. |
| D19 | Bounded novelty investigation after baseline evidence. | At most two candidates; review prior work, preregister, evaluate a feasible candidate or record a concrete blocker. Originality or improvement is not guaranteed. |
| D20 | Evidence-based offline demonstration record. | Test the application with application-only network restrictions; record exact conditions and pending manual rehearsal. |
| D21 | Project work stays in the extracted root. | Avoids accidental nested projects or unrelated parent work. Behavioral scope does not change filesystem permissions. |

## Change log template

For any change, add: decision ID, date/timezone, previous behavior, new behavior, reason, impacted estimand/requirements/tests, and actual validation. Do not silently erase earlier decisions. Keep the scope of an unavailable component visible.
D22 2026-12-12T13:49:42+05:30 • jsonschema moved from dev to runtime to enforce record validation. Python 3.12 and strict kit checks passed. CLI uses root-relative configs.
D23 2026-12-12T13:53:21+05:30 • Exact row bootstrap via multinomial counts on identical score vectors. Block draws weight block totals by sampled sizes. Refit groups duplicates. Tests cover paired ratios, fallback and refits.

D24 • 2026-12-12T15:00:00+05:30 • User requested full OBD after the initial sample. Add explicit all_eligible_indexed selection paired with a null row limit. Keep capped selection and the sample dashboard default unchanged. Validate the entire archive, use separate campaign windows and position 0, preserve original row offsets and verify hashes. Cache identical held-out features within a fold and encode training categories in batches. No change to targets, thresholds, DR, folds or uncertainty.

D25 • 2026-12-12T15:15:45+05:30 • C02 uses signed optimistic shrinkage for research point estimates only. Keep the application’s primary DR, intervals, diagnostic gate and existing comparisons unchanged. Absolute bias increased on poor overlap. Primary evidence covers one scenario and one comparator.

D26 • 2026-12-16T00:40:00+05:30 • Keep C02 v1 fixed and vary only its existing reward model within each paired scenario. This extends evaluation under D19 and D25. The failed primary comparison and mixed secondary results leave all production defaults unchanged.

D27 • 2026-12-16T00:48:30+05:30 • Extend C01 with a separate conservative binary diagnostic for known constant nominal probabilities, retaining the original globally normalized MSM and DR. The F01 earlier-minute forecasts assess factual agreement only. They may violate support and are excluded from decision paths.

D28 • 2026-12-16T01:03:37+05:30 • The owner requested CounterCheck as the project name. Use it throughout the current documentation, dashboard and presentations. Retain lowercase countercheck for the Python package and CLI. Historical log paths remain accurate. Share only project-authored presentation materials and aggregated findings, keeping submission PDFs and datasets local.

# Implementation plan and completion gates

Milestones are ordered by dependencies, not the dates in the original abstract. Those dates describe the submission plan and are not a verified current schedule. The user asked for an entire local build; complete all stages where feasible and clearly report blocked work.

## Stage 1: environment and one runnable slice

Resolve Python 3.12 dependencies and produce a real lock. Add a CLI entry point and typed configuration loaders. Implement the two-action Simpson generator with independent before/after samples, an evaluator-only exact expectation, and strict separation of logged data and oracle data. Add IPW and naive metrics, run metadata, a minimal JSON/CSV/HTML result, and a meaningful end-to-end smoke check.

**Gate:** a clean environment can run the documented simulate/evaluate/report commands on a small seed. Exact expectation checks match the fixture. A changed seed changes sampled data while leaving the configured expectations unchanged. Oracle files are not passed into estimator code. Dependency and command logs are recorded.

## Stage 2: estimators and reward models

Implement DM, IPW, SNIPW, DR, Switch-DR, restricted replay, all contracts, and cross-fitted fallback/LightGBM reward models. Add the overlap, model-error, and rare-reward scenarios. Handle constant-label folds without crashing. Add hand-value tests, synthetic consistency experiments, DR nuisance tests, and leakage tests.

**Gate:** exact tiny fixtures pass; stable high-overlap repeated-run estimates are consistent with their intended estimands; all rejection cases behave as specified. Native-to-OBP parity is attempted in its separate environment when available and is recorded separately from mathematical correctness.

## Stage 3: uncertainty and trustworthy verdicts

Implement paired bootstrap, explicit fixed-nuisance vs refit modes, resampling-unit metadata, overlap diagnostics, support flags, prespecified DR selection, and the constant-cap truncated-IPW empirical-Bernstein lower bound on its supported domain. Implement report schema validation and verdict rules.

**Gate:** interval construction is tested on known score fixtures, identical policies yield a zero paired difference, confidence methods expose their assumptions, and invalid support suppresses the conclusion. Run a preliminary multi-seed coverage experiment and preserve failures.

## Stage 4: real OBD workflow

Implement local data preparation and its provenance checks, compact frozen target-policy representations, fixed-position evaluation, the Random-to-BTS and BTS-to-Random paths, an early/late descriptive example, empirical benchmark intervals, and memory-aware batching. Make the optional OBP helper and its environment independently reproducible.

**Gate:** adapter tests pass on explicitly synthetic schema fixtures. With available licensed real data, both directions run on an auditable sample with dataset identity and cohort metadata. If external data or legacy reconstruction is unavailable, complete adapter/error behavior and mark the real benchmark gate blocked. A simulated adapter fixture never counts as a real-data result.

## Stage 5: binary synthetic confounding sensitivity

Implement the specified marginal sensitivity model, sort-and-scan extrema for the named normalized value/uplift, known-injected-confounding calibration, monotonicity checks, corner-enumeration parity, and a grid-bracketed tipping point. Add confounded and unconfounded validation scenarios. Return unsupported status for OBD sensitivity.

**Gate:** Lambda=1 matches the correct nominal normalized quantity, bounds expand with Lambda, tiny exhaustive reference optimization agrees, and the report never implies the bounds include sampling uncertainty. Check truth coverage over repeated synthetic datasets with the required qualification for finite-sample sensitivity bounds.

## Stage 6: dashboard and publication artifacts

Build the Streamlit experience with configuration validation, run-on-click behavior, result caching keyed by the entire configuration and code version, an OBD viewer, clear negative/inconclusive states, and download links. Complete self-contained HTML and local figure export.

**Gate:** the synthetic demo and export work in the prepared local environment; assets needed for the offline rehearsal are local; all visible results originate from a run record; no missing-data screen pretends to show real results; keyboard navigation and labels are usable; exported card matches dashboard units and numbers. Stage 9 owns the observed network-restricted rehearsal and its evidence.

## Stage 7: baseline evidence and independent audit

Run the configured baseline synthetic benchmark (100+ seeds), methods comparisons, coverage/width study, overlap and misspecification sweeps, confounding study, and available OBD runs. Save JSON/CSV and plots. Audit data leakage, statistical labels, provenance, and reproducibility. Start `docs/FINAL_REPORT.md` from actual artifacts, synchronize README commands, and rehearse the baseline demo. Finalize this report again after Stages 8 and 9.

**Gate:** installation from the recorded lock works; meaningful tests pass or their precise failures are disclosed; each requirement links to evidence; the verdict's method was fixed before looking at truth; a second run reproduces seeded outputs within declared numerical tolerances.

## Stage 8: bounded novelty investigation

Follow `docs/11_NOVELTY_PROTOCOL.md`. Establish the abstract's submitted differentiators, review primary prior work, and consider at most two feasible extensions. Predeclare a hypothesis, fixed baselines, development/evaluation separation, and meaningful comparison. Implement and evaluate at least one feasible candidate, or document the concrete blocker. Keep core estimator identities, identification assumptions, and the preregistered DR headline intact.

**Gate:** `docs/NOVELTY_AND_ABLATIONS.md` links prior work, hypotheses, attempts, ablations, actual observations, and limitations; the experiment journal contains every attempted candidate, including negative results. A negative or inconclusive study is a legitimate research conclusion, not evidence of new-method superiority. No novelty claim is made solely because a feature is missing from OBP.

## Stage 9: offline rehearsal and final delivery

Follow `docs/12_OFFLINE_DEMO_PROTOCOL.md`. Prepare dependencies, local inputs, assets, direct-interpreter launchers, and verified saved artifacts. Test application-only offline behavior where the environment permits, while keeping normal Codex connectivity. Supply saved commands for a later manual device-disconnected rehearsal when needed. Do not change system firewall settings or claim an unobserved test passed.

**Gate:** `OFFLINE_READINESS.md` records verified, partial, blocked, or not-run status with exact conditions and evidence. The synthetic pipeline, local dashboard, exports, and available real-data demonstrations have explicit individual statuses. Finalize the report and requirement matrix after this gate; retain incomplete scope visibly. Journals and local Git checkpoints or exact commit blockers complete the handoff.

## Completion levels

| Level | Minimum evidence |
| --- | --- |
| Official problem MVP | A standard OPE estimator on valid logged data and a concrete before/after disagreement, with an executable demo and a correct explanation. |
| Useful synthetic project | MVP plus tested estimators, diagnostics, labeled uncertainty, report export, and working synthetic dashboard. |
| Full abstract implementation | All promised modules, both actual OBD directions when data is available, uncertainty evaluation, binary sensitivity with its explicit scope, stress studies, verdict cards, and a documented demo. Record and explain methodological deviations. |
| Validated final submission | Full implemented scope plus reproducible evidence, honest limitations, complete user instructions, and no undisclosed blocked requirements. |

No stage is complete merely because its UI exists. When an external requirement is blocked, continue all independent stages and distinguish the resulting completion level explicitly.

## Checkpoint rule for every stage

Append significant implementation attempts to `IMPLEMENTATION_LOG.md`, record scientific experiments in `EXPERIMENT_LOG.md`, and refresh `PROJECT_STATUS.md`. Create a local Git commit after a coherent verified milestone, or record the exact Git blocker. A passing implementation with a negative research finding can be committed and documented as such. The additional user-requested workflow is complete only when the novelty investigation and offline readiness have honest evidence/status records; these do not change the organizer's original minimum scope.

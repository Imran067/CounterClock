# Novelty prompt: investigate and evaluate a bounded contribution

Implement the CounterCheck novelty protocol in this repository. Begin with the submitted differentiation, then investigate at most two bounded candidates and implement/evaluate at least one feasible experiment. Do actual local work and preserve negative findings; a proposal alone is not completion. Do not ask for routine reversible implementation decisions.

## Read and establish the baseline

Read `AGENTS.md`, `PLANS.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, `IMPLEMENTATION_LOG.md`, and `EXPERIMENT_LOG.md`, plus applicable nested instructions. Read `docs/11_NOVELTY_PROTOCOL.md`, `docs/NOVELTY_AND_ABLATIONS.md`, and the relevant statistical/evaluation contracts. Use `docs/10_SOURCES_AND_VERIFICATION.md` for primary-source pointers.

Inspect actual code and evidence. First implement and verify the feasible submitted differentiators: the ordered gap decomposition, both real-data directions, checked uncertainty, and supported binary tipping-point analysis. Record exact external blockers rather than mislabeling them complete; missing OBD does not prevent a clearly scoped synthetic experiment. Preserve the official MVP and do not create a new application direction.

## Register, implement, and evaluate

Review relevant primary prior work, recording what was actually read and any access gaps. Classify each candidate as reproduction, engineering integration, evaluation contribution, or proposed new method. An idea absent from OBP is not thereby original research.

Propose no more than two candidates, selected by relevance and local CPU/time feasibility. Before final evaluation, register the hypothesis, estimand, unchanged baseline, main change, development/final splits and seeds, metrics, uncertainty, failure/abstention handling, resource budget, and stopping rule in the tracking document and `EXPERIMENT_LOG.md`.

Implement and evaluate at least one feasible registered experiment with meaningful correctness checks. Use a small developmental pilot to measure cost, then freeze the final protocol. Previously inspected outputs are exploratory evidence; use untouched evaluation data for a confirmatory claim. Keep oracle truth outside fitting, threshold selection, policy construction, and candidate selection. Evaluate frozen outputs only in the evaluator. Keep DR as the declared headline; do not promote the method closest to test truth.

Retain every attempted final seed and negative/null/inconclusive result. Report actual counts and limitations. Do not invent results, discard difficult cases, or replace the fixed test set to obtain a positive finding. If no experiment is feasible, document the exact blocker and the smallest next action while continuing independent project work.

## Handoff

Append implementation attempts/outcomes to `IMPLEMENTATION_LOG.md`, registrations/runs/results to `EXPERIMENT_LOG.md`, and current scope/blockers to `PROJECT_STATUS.md`. Update `docs/NOVELTY_AND_ABLATIONS.md` from actual evidence and record methodology changes in `DECISIONS.md`. Follow the root Git checkpoint policy. Include supported findings and limitations in the final report, distinguishing a project contribution from verified research originality. Do not publish or submit externally.

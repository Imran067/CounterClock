# Protocol for differentiation and bounded novelty experiments

## 1. Purpose and source scope

CounterCheck must implement its submitted ideas faithfully and investigate a small, testable contribution beyond the ordinary baseline. This protocol requires actual implementation/evaluation work when feasible. It does not guarantee a positive result, a new mathematical method, or originality relative to all prior research.

The [organizer brief](../sources/organizer_brief.pdf), p. 8, asks teams to explain differences from the obvious baseline. Its p. 9 assigns 20% to Innovation / Novelty and includes originality in method, evaluation, or framing. **That is the supplied abstract/round-one rubric, not a verified finals scoring rubric.** Problem 3 itself permits standard OPE methods. A new estimator is therefore not a prerequisite for a defensible project contribution.

The [team abstract](../sources/abstract.pdf), p. 2 §6, proposes four differentiators: decomposition of the naive gap; real-data validation in both directions; checked uncertainty; and a confounding tipping point. Implement these under the corrected scientific contracts before expanding the project. Their presence in the proposal is not evidence that they have been implemented, improve performance, or are previously unpublished.

Use [the statistical specification](03_STATISTICAL_SPEC.md), [the OBD protocol](05_OBD_PROTOCOL.md), and [the testing/evaluation plan](06_TESTING_AND_EVALUATION.md) as the continuing correctness contracts. General primary-source pointers already reviewed for the kit are in [the source index](10_SOURCES_AND_VERIFICATION.md). No candidate-specific prior-work review or experiment is implied by this document.

## 2. First establish the submitted contribution

Record implementation and evidence for each item in [NOVELTY_AND_ABLATIONS.md](NOVELTY_AND_ABLATIONS.md):

| Submitted differentiator | Required implementation/evidence | Claim boundary |
| --- | --- | --- |
| Naive-gap decomposition | The declared synthetic policy/composition/drift decomposition, independent fixture checks, and an executable misleading-before/after example. | It is an ordered accounting decomposition. Real logs do not automatically identify its separate causal components. |
| Both real-data directions | Actual OBD runs, explicit positions/cohorts, valid target construction, diagnostics, and empirical-reference uncertainty. | Arm means are noisy empirical references. A synthetic adapter test does not satisfy real-data validation. |
| Checked uncertainty | Repeated independent synthetic experiments with coverage, width, failures, and uncertainty in measured coverage. | An interval's existence does not establish calibration; a two-seed smoke run cannot assess it. |
| Confounding tipping point | The specified binary sensitivity solver, independent checks, calibrated injected mechanism, bound path, and honest tipping status. | The sensitivity envelope is not a sampling interval; multi-action OBD remains unsupported. |

Work through these commitments first and verify the feasible components. Record genuine external blockers without implying completion. A missing real dataset does not prevent a separate, clearly scoped synthetic experiment. Never delay the official minimum merely to pursue an unbounded new idea.

## 3. Classify the contribution accurately

| Category | Meaning | Evidence needed |
| --- | --- | --- |
| Reproduction | A known method or published workflow implemented again. | Correctness/parity and attribution. |
| Engineering integration | Known components combined into a usable, auditable local workflow. | Working integration, provenance, correctness, and measured operational benefit when claimed. |
| Evaluation contribution | A useful new comparison, failure-mode analysis, ablation, or measurement within this project. | A specified question, fair baseline, independent evaluation, and transparent results. A broader novelty claim still needs prior-work review. |
| Proposed new method | A materially changed estimator, inference procedure, decision rule, or theoretical result. | A precise derivation/algorithm, assumptions, independent correctness tests, relevant prior-work review, and empirical or theoretical evidence appropriate to the claim. |

Do not call a method new merely because it is absent from OBP, unfamiliar to the team, or newly implemented in this repository. Do not label an engineering combination as a new causal estimator. Use qualified language such as “project contribution,” “candidate extension,” or “not established as original research” when the evidence supports only that scope.

## 4. Select at most two bounded candidates

After the baseline is working, review primary sources relevant to the intended contribution: original papers, authors' materials, official implementations, and dataset documentation. Start from the kit's source index and follow directly relevant references as needed. Record exact URLs/revisions, access dates, what was actually read, and the closest existing method. A citation title or search snippet alone does not establish absence of prior work.

Propose **at most two candidates in this build**, identified as C01 and C02. Choose by relevance, testability, and local resource cost rather than by which test-oracle result looks favorable. Implement and evaluate **at least one feasible experiment**; a plan alone does not satisfy this protocol. If neither candidate can be evaluated, record the precise prerequisite/error/resource limitation and the smallest next action. Continue the independent project work.

Keep the scope inside the existing CPU pipeline. Prefer a focused ablation, diagnostic evaluation, or small implementation extension. Do not introduce a new web stack, GPU model, paid service, large data acquisition, or unrelated hackathon problem merely to claim novelty.

Examples below are possible questions, not prescribed discoveries or verified improvements:

- **Diagnostic-abstention ablation:** compare the same frozen DR estimate/interval with interval-only reporting versus the specified diagnostic gate on valid-support synthetic stress cases. Measure wrong-direction claims and abstention together; a system that always abstains must not appear superior by hiding its lack of decisions. Both variants retain mandatory input/support validity checks. This is initially an evaluation contribution, not a new estimator or a guaranteed safety result.
- **Computation ablation:** compare a bounded-batch implementation with a small reference calculation using the same inputs, estimator, and uncertainty semantics. Check numerical equivalence and measure runtime/memory on the local machine. This is engineering evidence, not an improvement in causal identification or an automatic originality claim.

Select only questions supported by the actual baseline and available resources. A different justified candidate is allowed within the two-candidate cap; record the choice and its scope.

## 5. Register the experiment before final evaluation

Complete the candidate's registration in `docs/NOVELTY_AND_ABLATIONS.md` and append a matching entry to `EXPERIMENT_LOG.md` **before inspecting its final evaluation outputs**. Record:

1. Candidate ID/version, contribution category, closest prior work, and the concrete difference being tested.
2. A falsifiable hypothesis, explicit estimand, fixed baseline, and exactly one main change in the first ablation.
3. Data/scenario definitions, row counts, development/tuning versus final evaluation split, and disjoint seed lists or a deterministic split rule.
4. The primary metric, secondary metrics, failure/abstention denominators, uncertainty calculation, and criterion for interpreting the result.
5. Fixed model/threshold choices and any tuning procedure restricted to development data. Preserve the declared DR headline and its method rules.
6. Configuration/code/data identities, intended command, CPU/thread/memory settings, resource budget, and stopping rule.
7. How failures, unavailable runs, unfavorable results, and deviations will be reported.

Use a small pilot to measure execution cost and detect implementation defects. Label it developmental. Freeze the final protocol after the pilot; its inspected results are not an untouched final test. If previously inspected benchmark runs are reused, label that analysis exploratory. A confirmatory claim needs a new untouched evaluation set or seed list. Do not keep changing seeds until a preferred result appears.

Oracle values stay outside fitting, threshold selection, policy construction, and estimator selection. Evaluate frozen outputs against the oracle only in the evaluator. Do not promote a test-oracle-selected method into the headline. If an exploratory result motivates a revised candidate, record the revision and assess it on fresh evaluation data within the same bounded candidate scope.

## 6. Execute within the local budget

Implement the smallest coherent change and independent checks for the changed behavior. Reuse the existing simulator, score table, reports, and configuration system. Preserve the original baseline and output artifacts. New code must not silently alter the existing estimand or relabel an old method.

Choose workload sizes from the available CPU, memory, and time, using the pilot's measured cost. Prefer one controlled experiment to a large uncontrolled search. Save progress and exact commands so an interrupted experiment can resume. Novelty work does not waive the existing 100-seed requirement for a final coverage study; a smaller experiment must be described with its actual size and limits rather than upgraded into a broad statistical claim.

Keep every attempted final seed and method status. Report negative, null, and inconclusive findings alongside improvements. Show total attempted/completed/failed runs and all relevant denominators. For decision-abstention experiments, report both decision rate and conditional/unconditional errors so selective reporting cannot create a false improvement.

Offline execution is possible only when the implemented pipeline and prerequisites are already local. If the required primary literature is unavailable, record that review gap and limit originality claims. A lack of internet is not evidence that an idea is novel; it also need not prevent a feasible local experiment using prepared inputs.

## 7. Evidence and completion

Maintain these files with different roles:

- `IMPLEMENTATION_LOG.md`: chronological material attempts, code changes, exact commands, observed outcomes/failures, and next actions, including abandoned approaches.
- `EXPERIMENT_LOG.md`: preregistration, protocol changes, executed runs, actual configurations, measured results, failures, and artifact references.
- `PROJECT_STATUS.md`: current completion/blocker state and the next executable task.
- `docs/NOVELTY_AND_ABLATIONS.md`: a readable synthesis of submitted differentiation, prior work, candidate registrations, ablations, and allowed claims.

Record methodological changes in `DECISIONS.md` and include supported findings in the final report. Follow the root Git policy for validated local checkpoints; do not publish or submit anything merely because an experiment finished.

The novelty-work gate is satisfied when the submitted differentiators have evidence or explicit remaining blockers; at most two candidates are documented; at least one feasible registered experiment has been implemented and evaluated, or an exact blocker is recorded; and the final claims accurately reflect the observed evidence and prior-work coverage. A negative result can satisfy an honestly executed experiment. It does not establish an improvement, and a blocked experiment is not a completed one.

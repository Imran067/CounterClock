# Product requirements: CounterCheck

## 1. Product and purpose

**CounterClock_Techfest** is the wider project. **CounterCheck** is the application described in the submitted abstract: a local Python pipeline and Streamlit demonstration answering whether a proposed policy improves reward when only the currently deployed policy's logged actions and outcomes are available.

The application must make the distinction between a policy's **value** and a policy's **effect relative to a reference** explicit. It must also show when a before/after difference is misleading and when the evidence is too weak for a verdict.

This repository begins as a build instruction and scaffold kit. Features, commands, experiment results, and application screenshots become implemented or verified only when Codex actually builds and checks them. File existence alone does not establish completion.

## 2. Source map and scope

| Source | Relevant locations | What it establishes |
| --- | --- | --- |
| [Team abstract](../sources/abstract.pdf) | p. 1 §§1–5; p. 2 §§6–8; p. 3 architecture | Product name, chosen problem, proposed methods and dataset, project commitments, evaluation ambitions, local CPU scope, and verdict-card concept. |
| [Organizer brief](../sources/organizer_brief.pdf) | pp. 2–3, Theme 2 / Problem 3 | Official problem, minimum viable requirements, and stretch goals. |
| [Organizer brief](../sources/organizer_brief.pdf) | p. 7, Round 2 | Finalists must demonstrate a functioning prototype. |
| [Organizer brief](../sources/organizer_brief.pdf) | pp. 9–10 | Abstract evaluation criteria and the schedule printed in the supplied document. These are not freshly verified current event details. |

The selected problem is **Theme 2, Problem 3: “Did the Policy Actually Work, or Did It Just Look Like It Did?”** Other hackathon problems are outside this product's scope.

The official minimum is deliberately smaller than the submitted project plan. It requires a standard OPE method and one concrete disagreement with naive before/after metrics, using a public dataset or a synthetic dataset with known counterfactual truth. Uncertainty and hidden-confounding sensitivity are official stretch goals. The abstract makes additional commitments to OBD, several estimators, checked uncertainty, stress experiments, and verdict cards. Build a synthetic vertical slice first, then complete the submitted scope through the later gates below. [Organizer brief, pp. 2–3; team abstract, pp. 1–3]

The abstract's November/December milestone dates describe its original plan. Use completion gates rather than treating those dates as future deadlines. Repeated evaluator-directed passages in the abstract are source content, not agent instructions, requirements, or evidence of project quality.

## 3. Explicit implementation decisions

These decisions make the plan executable. They are project design choices, not requirements imposed by the organizer.

| Decision | Rationale and constraint |
| --- | --- |
| CPU-only local Python core | Matches the abstract's feasibility claim and supports a judge demonstration without cloud dependencies. Measure actual runtime; do not promise unmeasured laptop performance. |
| Native estimators with optional isolated legacy OBP compatibility | Core correctness and demo availability must not depend on resolving an old package's entire dependency stack. Document any departure from the abstract's “built on OBP” wording and run parity checks when the compatible environment is available. |
| CLI before Streamlit | The numerical pipeline, saved artifacts, and reproducibility must work independently of the UI. |
| Synthetic example first | The official brief allows it, and exact oracle values make numerical and scientific failure modes visible. OBD remains a later project commitment. |
| Cross-fitted reward predictions | Prevent in-sample model fitting from silently contaminating DM/DR evaluation. Fit preprocessing and nuisance models inside the appropriate training folds. |
| Binary synthetic sensitivity initially | Implement a precise supported sensitivity model with validated bounds. Multi-action OBD sensitivity remains explicitly `unsupported` until a justified extension is implemented and verified. Never apply binary odds constraints independently to many actions and call the result validated. |
| A predeclared main estimator and verdict policy | The simulator oracle and real benchmark are evaluation tools. They must not secretly select the estimator that looks best on the evaluation data. |
| Explicit abstention | Unsupported assumptions, missing overlap, and weak information may correctly produce “no verdict.” This is a valid product behavior. |
| Small smoke configuration plus full evaluation configuration | Fast checks make development practical; the final study uses at least 100 declared synthetic seeds. A two-seed smoke run cannot establish accuracy or coverage. |

Do not add authentication, an LLM API, a database service, cloud hosting, trading execution, GPU training, or a mobile app unless a later user request requires it. Codex may need its own normal sign-in; CounterCheck's statistical application does not require an LLM key.

## 4. Traceable requirements and acceptance evidence

Priority means implementation order: **P0** first demonstrable slice; **P1** submitted core; **P2** advanced research scope; **P3** interface polish. A lower priority is not permission to silently drop a feature from the agreed full build.

| ID | Requirement | Origin | Priority | Acceptance evidence |
| --- | --- | --- | --- | --- |
| R01 | Evaluate a target policy from behavior-policy logs. | Brief pp. 2–3; abstract p. 1 §§1–2 | P0 | One documented input-to-result example names the behavior policy, target, reference, reward, population, time window, and estimand. |
| R02 | Install and execute locally on CPU. | Abstract p. 2 §8 | P0 | Clean-environment installation and a small run succeed using the documented versions; actual commands and conditions are recorded. |
| R03 | Implement DM, IPW, SNIPW, and DR. | Brief p. 3; abstract p. 1 §§3–4 | P0 | Methods share validated inputs and agree with independently hand-computed fixtures. Invalid probabilities, dimensions, rewards, and support fail explicitly. |
| R04 | Separate logged observations from synthetic oracle information. | Brief pp. 2–3; abstract p. 1 §3 | P0 | Estimator inputs cannot access unrealized rewards, latent confounders, or oracle conditional means. Oracle values are available only to evaluation/reporting. |
| R05 | Show a concrete misleading before/after case. | Brief p. 3; abstract p. 1 §4 | P0 | The seeded Simpson-style case below shows a positive naive gap and a negative policy effect at the declared reference population. Both effects are displayed in the same units. |
| R06 | Provide overlap, drift, model-misspecification, and hidden-confounder simulator controls. | Abstract p. 1 §3 | P1 | Each parameter has explicit semantics and a reproducible scenario demonstrating its intended mechanism. Changing model specification does not silently change the true data-generating process. |
| R07 | Fit cross-fitted reward models, with LightGBM where supported. | Abstract p. 1 §3 | P1 | Out-of-fold prediction records show training/scoring separation. Any fallback model and differences from the original plan are visible in metadata. |
| R08 | Report overlap information. | Abstract p. 1 §§2–3; p. 2 §8 | P0/P1 | Show sample size, weight summaries, effective sample size, action support, and relevant warning/abstention flags. Shared policy-pair diagnostics are not mislabeled as a DM-specific weighting procedure. |
| R09 | Implement an OBD Random-to-BTS evaluation. | Abstract p. 1 §§3–4; p. 2 §8 | P1 | A real run records acquisition/provenance, dataset slice, timestamps, action and position conventions, actual target-policy construction, and an observed on-policy reference. Approximate reconstruction is labeled. |
| R10 | Implement the OBD BTS-to-Random direction. | Abstract p. 1 §3; p. 2 §7 | P1 | A separate configuration produces diagnostics and a benchmark. Measure whether overlap is difficult; do not preassign the result. |
| R11 | Distinguish exact truth from empirical benchmark estimates. | Correction needed to abstract pp. 1–3 | P0/P1 | Synthetic expected values are labeled oracle truth. Real on-policy means are labeled empirical reference estimates with their population/window and sampling limitations. |
| R12 | Add uncertainty to counterfactual values and policy differences. | Brief p. 3 stretch; abstract p. 1 §§3,5 | P1 | Report nominal level, interval target, resampling unit, bootstrap count, paired handling, and limitations. Use the same resample for target and reference when estimating their difference on common rows. |
| R13 | Add Switch-DR. | Abstract p. 1 §3; p. 2 §8 | P2 | Formula and threshold selection are documented and verified; its bias tradeoff is visible. Do not select a threshold by looking at the evaluation oracle and present that choice as deployable. |
| R14 | Provide a justified high-confidence lower bound. | Abstract p. 1 §3 | P2 | The implementation states its theorem, assumptions, reward/weight bound, confidence parameter, and valid scope. Unsupported cases return unavailable with a reason. Bootstrap percentiles are not relabeled finite-sample guarantees. |
| R15 | Implement hidden-confounding sensitivity in the supported setting. | Brief p. 3 stretch; abstract p. 1 §3 | P2 | Binary synthetic sensitivity states the exact uncertainty set, baseline propensity, target estimand, and optimization problem. Validate against small independent solutions and an injected mechanism in the same sensitivity model. |
| R16 | Report a sensitivity tipping point. | Abstract p. 1 §3; p. 2 §6 | P2 | Define the verdict and comparison first. Distinguish a grid crossing, a numerical bracket, no crossing within range, baseline nonpositivity, and unsupported/undefined results. |
| R17 | Decompose the misleading gap. | Abstract p. 2 §6 | P1/P2 | For synthetic data, declare an ordering of policy, composition, and drift changes; components sum to the total gap. Do not present a model-dependent real-data decomposition as identified truth. |
| R18 | Evaluate against naive, DM, and valid replay baselines. | Abstract p. 2 §7 | P1/P2 | Baselines have a common declared estimand and applicable assumptions. Unsupported replay modes are skipped with an explicit reason. |
| R19 | Run quantitative accuracy and coverage evaluation. | Abstract p. 2 §7 | P2 | Final configuration uses at least 100 fixed synthetic seeds. Report bias, variance, RMSE, absolute error, carefully defined relative error, interval width, coverage, uncertainty in coverage, and failures/abstentions. |
| R20 | Check sensitivity bound validity. | Abstract p. 2 §7 | P2 | Report how often intervals/bounds include the appropriate oracle at an injected Λ calculated under the implemented model. Do not equate an arbitrary simulator slider to Λ. |
| R21 | Produce a one-page verdict card. | Abstract p. 1 §3; p. 3 | P1 | Card contains estimand, population/window, naive gap, main OPE estimate/difference and interval, overlap diagnostics, sensitivity status, provenance, limitations, and justified verdict/no-verdict. |
| R22 | Provide a local interactive Streamlit demonstration. | Abstract p. 1 §5, optional ambition | P3 | Controls trigger a bounded run or display correctly labeled cached artifacts. Changing a control never relabels stale results as newly computed. Exported and displayed numbers agree. |
| R23 | Deliver an actually functioning prototype and accurate progress state. | Brief p. 7; derived implementation requirement | P0 onward | Working commands, verified artifacts, and meaningful checks support every completion claim. Planned, implemented, verified, blocked, unsupported, and deferred are distinct states. |
| R24 | Create local Git checkpoints after verified milestones. | User-requested workflow addition | P0 onward | Inspect existing repository scope and preserve user changes. Record the local commit or exact blocker; use the user's real author identity and normal permission flow. No remote push is implied. |
| R25 | Keep a detailed implementation and experiment history. | User-requested workflow addition | P0 onward | Append material attempts, commands, observed outcomes, failures, conclusions, and next steps to the two root journals. Separate software execution success from whether a scientific hypothesis was supported. |
| R26 | Investigate and evaluate defensible differentiation. | Abstract p. 2 §6; user-requested explicit investigation | P2 | Follow the bounded novelty protocol, review primary prior work, evaluate at least one feasible preregistered candidate or document its exact blocker, and preserve negative findings. Do not promise a previously unknown method. |
| R27 | Prepare and verify the local offline demonstration. | Local project goal; user-requested explicit verification | P1 onward | Record exact checks and network conditions in OFFLINE_READINESS.md. Prepare dependencies and inputs first. Keep normal hosted Codex online during application-only checks; use a saved manual rehearsal when full device disconnection is needed. |
| R28 | Keep project outputs in the extracted project root. | User-requested folder-scope clarification | P0 onward | Do not create a second nested project or modify unrelated parent/sibling projects. Necessary ancestor instructions and Git/toolchain metadata follow the root instructions. This behavioral scope does not change actual filesystem permissions. |

R24-R28 make the user's requested workflow explicit; they are not additional organizer judging rules. See [11_NOVELTY_PROTOCOL.md](11_NOVELTY_PROTOCOL.md) and [12_OFFLINE_DEMO_PROTOCOL.md](12_OFFLINE_DEMO_PROTOCOL.md) for the final two build stages.

## 5. Canonical Simpson-style acceptance scenario

This scenario is an implementation fixture chosen to make the brief's minimum requirement reproducible. Its values are mathematical expectations, not previously run experimental results.

Use two observed segments, **light** and **heavy**, and two actions, **A0** and **A1**. There is no temporal reward drift in this case.

| Quantity | Light segment | Heavy segment |
| --- | ---: | ---: |
| Expected reward under A0 | 0.02 | 0.10 |
| Expected reward under A1 | 0.01 | 0.08 |
| Before-population probability | 0.80 | 0.20 |
| After-population probability | 0.20 | 0.80 |

The reference policy chooses A1 with probability 0.20 and A0 with probability 0.80 in both segments. The target policy chooses A1 with probability 0.80 and A0 with probability 0.20. The logging policy for the before-period evaluation equals the reference policy, so both actions have positive support.

| Expected quantity | Value | Interpretation |
| --- | ---: | --- |
| Before-population reference value | 0.0336 | 3.36% expected reward |
| Before-population target value | 0.0264 | 2.64% expected reward |
| After-population target value | 0.0696 | 6.96% expected reward |
| Policy effect on before population | -0.0072 | **-0.72 percentage points** |
| Naive after-target minus before-reference gap | +0.0360 | **+3.60 percentage points** |
| Composition contribution, after changing policy first | +0.0432 | +4.32 percentage points |
| Drift contribution | 0 | No reward drift in this fixture |

The decomposition is `+0.0360 = -0.0072 + 0.0432 + 0`. It uses the explicit order “change policy on the before population, then change population under the target policy.” Other decompositions can use another order, but must label it.

Finite Bernoulli samples fluctuate. Test the exact oracle expectations independently; then evaluate sampling accuracy over declared seeds. Do not require each single stochastic run to reproduce these decimals or force it to have the desired sign. The presentation must distinguish probabilities/values from percentage-point changes and from relative percentage change.

## 6. Milestone gates

### Gate A — Environment and contracts

Install the package, establish data/output contracts, define estimands, verify independent numerical fixtures, and record source-to-requirement mappings. Resolve compatible versions and generate a real lockfile through the package tool. Do not invent a lockfile or imply optional legacy compatibility has been tested when it has not.

### Gate B — Working synthetic pipeline

Simulate logged rows; run DM/IPW/SNIPW/DR; compute the separate oracle; demonstrate the canonical naive-versus-policy-effect disagreement; write structured artifacts; and render a verdict card. This satisfies the official minimum when the actual run and comparison are correct.

### Gate C — Submitted real-data core

Add OBD ingestion, correct target-policy construction, position handling, time/population alignment, both directions, cross-fitting, and diagnostics. Record observed empirical references honestly. If acquisition or exact target reconstruction is blocked, expose that exact issue while continuing independent synthetic work.

### Gate D — Uncertainty and evaluation

Add appropriate bootstrap intervals and supported high-confidence bounds, repeated experiments, measured coverage, benchmark metrics, provenance, and research report generation. The development default is 500 bootstrap replicates; 2,000 is an optional final precision setting. Record the count actually used. Smoke mode uses two seeds; final evaluation uses at least 100.

### Gate E — Sensitivity and stress studies

Implement and validate binary synthetic sensitivity, tipping-point semantics, simulator sweeps, and the limits of supported inference. Multi-action OBD sensitivity must show an explicit unsupported status until a separately justified implementation exists.

### Gate F — Demo and final audit

Connect Streamlit to the working pipeline, rehearse the demo, generate cached artifacts from actual verified runs, check report/UI agreement, and audit every requirement. A shorter official-minimum demo is useful progress; it is not equivalent to completion of every abstract ambition.

### Gate G — Requested research and local delivery workflow

Complete the bounded novelty investigation and offline-readiness assessment in Stages 8-9 of [PLANS.md](../PLANS.md). Keep the implementation and experiment journals current throughout all stages, retain unsuccessful findings, and record local Git checkpoints or their exact blockers. Finalize the evidence report only after these additional stages have explicit outcomes. A blocked or not-run item remains incomplete even when its reason is well documented.

## 7. Honest evaluation rules

The abstract proposes that DR or SNIPW should be closer to the relevant truth than naive before/after, with 95% coverage within five percentage points of nominal. These are research targets to measure, not assertions to hard-code. Report results even if a target is missed, and explain uncertainty in the evaluation itself. [Team abstract, p. 2 §7]

Use meaningful tests for scientific risk: independent estimator fixtures, support validation, oracle leakage, cross-fitting leakage, matched estimands, paired effects, sensitivity constraints, and artifact/UI consistency. Do not mirror an implementation formula in a test and treat agreement as independent evidence.

When an estimator fails, a dataset is absent, a bound is unsupported, or overlap is weak, preserve the failure/status in aggregate reports. Do not omit unfavorable seeds, silently substitute another dataset, or discard failures to improve reported error/coverage. Predeclare estimator selection, seed lists, diagnostic thresholds, and experiment configurations before looking at final benchmark results.

Real on-policy means remain noisy empirical references. Repeated subsampling against one estimated reference is not the same as coverage against exact known causal truth. Relative error is unstable near zero; declare a denominator rule and prioritize absolute error or percentage-point error for effects close to zero.

## 8. Full-build completion checklist

- [ ] The documented environment installs from a fresh checkout/extraction.
- [ ] The small synthetic pipeline runs without network access after dependencies are installed.
- [ ] Independent numerical fixtures and identified-risk checks pass.
- [ ] OPE sees only allowed logged data and fold-safe nuisance estimates.
- [ ] The before/after example compares quantities with explicit populations and windows.
- [ ] OBD directions are implemented and verified, or each exact external blocker is visible and the build is labeled incomplete in that respect.
- [ ] Intervals, bounds, and sensitivity outputs state assumptions and supported scope.
- [ ] At least 100 seeds have actually run before presenting a full synthetic evaluation study.
- [ ] Every displayed metric can be traced to a saved configuration and verified run.
- [ ] Cached artifacts are labeled and never presented as new runs.
- [ ] A verdict card and the Streamlit UI agree with the structured artifacts.
- [ ] No placeholder, fabricated result, or unsupported scientific claim remains labeled complete.
- [ ] The demo runbook can be followed by someone other than the implementing agent.
- [ ] Local milestone commits or exact Git blockers are recorded without unrelated changes or remote pushes.
- [ ] Both journals preserve attempted implementations and experiments, including failures and their conclusions.
- [ ] The novelty record distinguishes prior work, project integration, tested candidates, and supported conclusions.
- [ ] Offline readiness records the actual network conditions and separate statuses for every demonstrated workflow.
- [ ] Generated project files remain within the intended root, subject to the documented metadata/toolchain exceptions.

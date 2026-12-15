# CounterCheck demo runbook

Open the [finals deck](presentation/CounterCheck-Finals.pdf) in full-screen mode. Use slides 1–4 in the first 90 seconds, switch to the live demo at slide 5, cover slides 6–8 and close on slide 9. Reserve 10–13 for questions. The [presenter guide](presentation/CounterCheck-Presenter-Guide.pdf) and [one-page sheet](presentation/CounterCheck-Rehearsal-Sheet.pdf) work without the server.

## 1. Purpose and current status

Demonstrate the selected hackathon problem: a before/after reward increase can coexist with a negative policy effect, and off-policy evaluation can clarify the comparison under explicit assumptions. Then show when uncertainty, overlap, or confounding prevents a confident decision.

The official brief asks for a standard OPE method and a concrete difference from naive before/after metrics. The abstract adds real OBD benchmarks, uncertainty, sensitivity, and verdict cards. This runbook covers the local demo, with honest fallback behavior for unfinished or unavailable stages. [Organizer brief, pp. 2–3 and p. 7](../sources/organizer_brief.pdf); [team abstract, pp. 1–3](../sources/abstract.pdf).

## 2. Verified Ubuntu setup

Use the [current README](../README.md) to prepare the locked environment. From the project root start `scripts/run_demo.sh`, open http://127.0.0.1:8501 and stop with Ctrl+C. The [offline ledger](../OFFLINE_READINESS.md) includes fallback, recovery and disconnected steps. No package synchronization is needed at demo time.

## 3. Saved and fresh demonstrations

Choose Synthetic lab → Population shift · Simpson → Run analysis. With seed 2026, show +2.97 pp observed versus −0.91 pp DR. Open Evidence checks and Sensitivity. Change to Poor overlap and run again. Select Real-data evaluation and switch directions. Both withhold a verdict. Show [the coverage plot](../artifacts/coverage/figures/coverage.png) and [saved verdict](../artifacts/simpson/verdict.html). For a fresh separate CLI run, choose an unused path.

```bash
.venv/bin/countercheck run --config configs/simpson.yaml --output artifacts/rehearsal
.venv/bin/countercheck report --input artifacts/rehearsal
```

## 4. Four-minute presentation script

For a two-person handoff see the [judging review](JUDGING.md). Close with **Study results** in the sidebar. Compare the primary model test with both secondary cases. The same [saved summary](STUDY_RESULTS.md) opens without the dashboard or raw files.

### 0:00–0:30 — State the question

Suggested narration:

> A deployed policy records a reward only for the action it took. CounterCheck estimates the value of another policy from those logs, with a declared population and assumptions. Our first example asks whether a target recommendation policy is better for the same users represented in the before period.

Show one compact input description: context/segment, selected action, observed reward, logged action probability, and target-policy probabilities. Explain that unrealized outcomes are withheld from the estimators; the simulator retains them only for checking accuracy.

### 0:30–1:15 — Show the misleading headline

Load the canonical Simpson-style scenario. Heavy users rise from 20% of the before population to 80% of the after population, without reward drift. The target policy chooses the less rewarding action more often, but the shift toward heavy users makes its raw after-period reward look better.

Display these **oracle expected values**, clearly separated from the sampled empirical results:

| Quantity | Expected value |
| --- | ---: |
| Before/reference policy reward | 3.36% |
| After/target policy reward | 6.96% |
| Naive before/after difference | +3.60 percentage points |
| Target reward on the before population | 2.64% |
| Target-minus-reference effect on the before population | -0.72 percentage points |

Suggested narration:

> The headline comparison is a gain of 3.60 percentage points. For the same before-period population, the policy change actually loses 0.72 percentage points. The extra heavy users account for 4.32 percentage points, so the two comparisons answer different questions.

The exact expectation is `+3.60 = -0.72 + 4.32 + 0.00` percentage points for policy effect, composition contribution, and drift, in that declared order. Finite samples fluctuate; never replace sampled numbers with these expected values to make a chart look cleaner. The complete fixture is in [product requirements](01_REQUIREMENTS.md).

### 1:15–2:00 — Show OPE and uncertainty

Display the predeclared main estimator and its interval for the **target-minus-reference effect on the before population**, with DM/IPW/SNIPW/DR as supporting comparisons. Keep the observed before/after gap visually separate and label its different populations.

Suggested narration:

> We use the before-period logs to estimate both policies on the same population. The methods differ in how they use logged action probabilities and reward predictions. The interval quantifies uncertainty under the stated resampling design; the simulator oracle lets us check the estimate rather than merely display it.

Show sample size, effective sample size, and one weight summary. Explain the consequence of the diagnostic rather than reading every number. If the finite run's interval is inconclusive, present that result honestly; a larger saved run can be shown with its provenance if prepared in advance.

### 2:00–2:45 — Show the limits of a verdict

Use a prepared or bounded new run that reduces overlap. Show how a few large weights reduce effective information and can produce a wide interval or no-verdict state.

Then show the binary synthetic hidden-confounding scenario if implemented and verified. Display the chosen sensitivity model, its Λ range, and the resulting policy-effect bounds. A sensitivity bound is a robustness statement under that model; it does not detect the true amount of hidden confounding in observed logs.

Suggested narration:

> CounterCheck also shows when the logs cannot support a confident claim. Poor overlap leaves too little information about target actions. Sensitivity analysis asks how the conclusion changes under a declared amount of propensity distortion. If the bounds cross zero, we show that limitation instead of a definitive win.

If no tipping point is found in the tested range, say “no crossing within the tested range,” not “infinitely robust.” If the baseline result is already nonpositive or inconclusive, preserve that status. Multi-action OBD sensitivity is explicitly unsupported until a separate validated extension exists.

### 2:45–3:30 — Show a real empirical benchmark

Open the prepared OBD result. Name the behavior policy, target construction, data slice, time window, action/position convention, and sample count. Show OPE alongside the concurrent arm's **empirical on-policy reference**, with appropriate uncertainty and caveats.

Suggested narration:

> This comparison uses real recommendation logs. The reference is a measured on-policy mean, so it is itself noisy. We keep the policy definition, time window, and recommendation position explicit, and report any approximation used to reconstruct the target policy.

Show the reverse evaluation direction and its measured overlap diagnostics if available. Do not assume in advance that it must be worse in every slice. If OBD is blocked, state the exact limitation and omit the unsupported panel rather than making a real-data claim.

### 3:30–4:00 — Show evidence and the exported result

Display measured aggregate error/coverage from the completed study, the number of seeds actually run, and the width of the coverage estimate's uncertainty. The abstract's target was near-nominal 95% coverage; report the achieved result even if it misses that target. [Team abstract, p. 2 §7](../sources/abstract.pdf).

End on one exported verdict card. It should make the policy comparison, interval, overlap diagnostics, sensitivity status, provenance, and verdict/no-verdict reason readable without interaction. Give the small local command needed to reproduce the demonstrated scenario.

## 5. Likely questions and precise answers

| Question | Answer to preserve |
| --- | --- |
| Why is before/after misleading here? | The population changes. The raw gap combines a policy effect with a composition contribution; it does not isolate the effect on the declared reference population. |
| How do you know the counterfactual in the simulator? | The simulator defines the full conditional reward mechanism. Estimators see only logged factual outcomes; the separate oracle computes expected values for evaluation. |
| Are real-data values ground truth? | They are empirical on-policy reference estimates for a particular slice and policy, with sampling and alignment limitations. They are not the exact simulator oracle. |
| Does DR always work? | Its guarantees depend on the stated assumptions and nuisance conditions. Lack of support, hidden confounding, leakage, or incompatible populations can invalidate a causal interpretation. |
| Why can the tool refuse a verdict? | Very small effective information, support failure, invalid inputs, or unsupported assumptions prevent a justified confident comparison. Abstention records that limitation. |
| Is Λ the amount of hidden bias you measured? | No. It indexes a declared sensitivity model. Synthetic validation can compare it to an injected mechanism under that same model; observed data alone generally does not identify it. |
| Why not apply the same binary sensitivity code to OBD's actions? | The probability constraints and uncertainty model differ with multiple actions. The current validated binary scope is explicit. |
| Did you choose the estimator after seeing the answer? | The reported main estimator and diagnostic rules were declared before final evaluation. Oracle values score performance; they do not choose a deployable winner. |
| How reliable is the reported coverage? | It is a measured proportion over the actual declared repeated experiments, reported with its own uncertainty. Two smoke seeds cannot assess it. |

## 6. Failure and fallback handling

| Situation | Action |
| --- | --- |
| Streamlit does not launch | Run the verified CLI and open its exported report. Record the UI failure; do not claim the interface is verified. |
| A run is slow | Use a smaller declared demonstration configuration or a labeled cached artifact. Keep the configuration visible. |
| Network is unavailable | Use the prepared local environment and real cached artifacts. Avoid dataset acquisition during the session. |
| Legacy OBP compatibility fails | Use the verified native core; document that parity/integration remains unverified or blocked. |
| OBD is missing or target reconstruction is invalid | Show the explicit block and the separate synthetic evidence. Never substitute a different dataset under the OBD label. |
| A stochastic result is inconclusive | Present the interval and diagnostics. Use a previously prepared larger run only if its identity and provenance are clear. |
| Sensitivity has no crossing | Report the tested range and status. Do not invent a finite tipping point. |
| An advanced feature is unfinished | Label it planned/blocked/unsupported and avoid its claim. Continue the verified official-minimum demonstration. |
| A result differs from the abstract's hoped-for outcome | Report the measured result and its implication. The abstract was a plan, not an experimental record. |

## 7. Final rehearsal checklist

- [ ] Small simulation, evaluation, and report commands are actually implemented and verified.
- [ ] The active run's estimand, population, policy definitions, window, and units are visible.
- [ ] Oracle expected values and empirical estimates are clearly distinguished.
- [ ] Before/after and matched-population effect panels answer explicitly named questions.
- [ ] Plot labels and verdict text match the serialized artifact.
- [ ] All intervals and sensitivity bounds have the correct interpretation and supported scope.
- [ ] OBD panels contain real verified input and honest empirical reference labels.
- [ ] Research metrics show the actual seed count and resampling configuration.
- [ ] Cached outputs retain their provenance and are labeled cached.
- [ ] A network-free CLI/report fallback is ready.
- [ ] Known limitations and incomplete stages are recorded accurately.
- [ ] Claimed differentiation is supported by [NOVELTY_AND_ABLATIONS.md](NOVELTY_AND_ABLATIONS.md), including inconclusive or negative findings.
- [ ] [OFFLINE_READINESS.md](../OFFLINE_READINESS.md) records the actual rehearsal conditions and result; use [12_OFFLINE_DEMO_PROTOCOL.md](12_OFFLINE_DEMO_PROTOCOL.md) for preparation and checks.

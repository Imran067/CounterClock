# CounterCheck judging review

The supplied Perceptron organizer brief sets out Theme 2 Problem 3 on pages 2–3, team and round rules on pages 6–7 and scoring on pages 9–10. Both PDFs in references match the corresponding project sources byte for byte. This is an independent reading of the team abstract (pages 1–3) and the working build. The brief assigns these weights to the **Round 1 plan**. It calls for a functioning prototype at finals and does not specify a separate weighted finals rubric.

| Criterion | Weight | Abstract / 5 | Build readiness / 5 | Evidence and remaining risk |
|---|---:|---:|---:|---|
| Problem understanding and relevance | 20% | 5 | 5 | The simulator isolates changing audience mix. Explain that action outcomes are missing and the target comparison fixes the before population. |
| Technical soundness and feasibility | 25% | 3 | 4 | The proposal treats arm means as known truth and overstates bias from estimating propensities. The build distinguishes noisy benchmarks, checks support and uses out-of-fold predictions. Historical BTS probabilities remain unresolved. |
| Innovation and novelty | 20% | 3 | 4 | The four proposed features integrate established methods. Paired ablations now test what actually helps. There is no demonstrated first-in-literature result. |
| Clarity and structure | 10% | 4 | 5 | The architecture and schedule are concrete. The demo separates sampled results from exact expectations and shows what would change a decision. |
| Impact and rigor of evaluation | 15% | 4 | 4 | Seven stress scenarios and full first-position logs give useful comparisons. Comparing against naive change requires matched policies. Hidden confounding defeated ordinary interval coverage. No deployment impact has been measured. |
| Team fit and readiness | 10% | 4 | 4 | Two members fit the maximum of three. Roles and milestones are explicit. The documents give little evidence of past experience. A disconnected presentation-machine rehearsal is pending. |

Multiplying each rating by its weight gives **3.75/5 (75/100)** for the submitted plan and **4.30/5 (86/100)** as a readiness check using the same lens. The second rating includes the judge-facing evidence page and follow-up study. Neither is a panel score, a measured gain in judge ratings or a prediction of normalized rank.

## What to demonstrate

1. Imran can start with the live Simpson run and explain why the same-population comparison reverses the apparent gain. Open Sensitivity and distinguish the binary odds distortion range from sampling uncertainty.
2. Yogesh can switch to the full release, campaign all, in both directions. Show how millions of observations still leave policy mismatch unresolved. Ask for the timestamped deployed action probabilities and support evidence before making a rollout claim.
3. Close with the saved study results in the sidebar. Explain both the strongest comparator and the failure case. Keep DR as the decision estimator. The two handoffs follow the roles in the abstract.

Use the [demo runbook](08_DEMO_RUNBOOK.md), [evidence report](FINAL_REPORT.md), [full archive audit](FULL_OBD.md) and [ablation register](NOVELTY_AND_ABLATIONS.md) for questions. Preserve the submitted PDF. For future presentation material, omit reviewer-directed content and replace claims of known real-world truth with observed benchmark rates and their sampling uncertainty.

## Follow-up evidence for questions

Use [Study results, section 4](STUDY_RESULTS.md) to show why coverage and average prediction error alone are inadequate. The calibrated outer region included the true effect every time but never identified its sign. A historical forecast reduced propensity error by 85–90% but still missed tolerance on 40–46% of rows. The new evidence strengthens the evaluation without establishing a unique algorithm, changing the self-ratings or authorizing deployment. The expanded scoped rehearsal passed with the full saved results. A physically disconnected device check remains pending.

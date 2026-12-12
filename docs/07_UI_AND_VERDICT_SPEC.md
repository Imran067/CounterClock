# Dashboard, verdict card, and report specification

## 1. Product question

CounterCheck should help a judge or developer understand **what the current evidence says about a policy change**. The first view should show the discrepancy between the naive metric and the matched-population policy estimate, explain it in plain language, and expose the assumptions that matter. Numerical output must come from validated run records.

Use the app title **CounterCheck** and the subtitle **Did the policy actually work?** Mention CounterClock_Techfest only in project metadata. Use a restrained, readable layout with local system fonts, clear contrast, labeled plots, and text alongside color. Avoid decorative animation and dashboard filler.

## 2. Pages or tabs

| View | Contents |
| --- | --- |
| Overview | Scenario description, target/reference/population, naive gap, primary OPE uplift and interval, oracle or empirical reference, verdict and key limitation. |
| Synthetic lab | Preset selection; explicit population mix, overlap, drift, model error, hidden assignment/outcome strengths, rows, seed; Run button and progress. |
| Estimators | DM/IPW/SNIPW/DR/Switch-DR comparison with aligned units, intervals and method notes; supported replay status. |
| Evidence checks | ESS, weight tails, support status, click count, cross-fit/model details, bootstrap assumptions, formal-bound status. |
| Confounding sensitivity | Binary-only envelope, Lambda axis, nominal normalized result, tipping bracket and scope explanation. |
| Real-data evaluation | Data provenance and status, campaign/position/time selection, completed runs in both directions, approximate-policy mismatch notes. |
| Exports | HTML card, CSV, JSON, local plots, and exact command/config used for this result. |

It is acceptable to combine these into fewer tabs as long as the top-level result stays clear. Advanced controls belong in an expandable section. The user's first interaction must not require understanding internal file names or model class names.

## 3. Default demonstration

Default to the Simpson preset. Before running, show **Ready to run** with the configured scenario and clearly marked analytical expected values if previewed. Do not fill an experimental chart with fixture numbers and label it a completed run.

After a run, show:

- Naive after-minus-before change in **percentage points**.
- OPE target-minus-reference estimate for the **before population**, with its named interval.
- Exact synthetic population effect in an **evaluation-only** panel, so it is clear the estimator did not see it.
- A composition/decomposition chart using the chosen ordering and oracle quantities, distinct from observed sample results.

The canonical exact expectations are naive +3.60 points, policy effect -0.72 points, composition +4.32 points, and drift zero. The observed data and estimator results fluctuate; display actual values with intervals. Do not add a "correct result" badge solely because the point estimate agrees with a desired narrative.

## 4. Verdict logic

The primary ordinary estimator is fixed to DR before outcomes are examined. Keep two separate fields:

1. **Interval direction:** `positive`, `negative`, `overlaps_zero`, or `unavailable` for the primary paired uplift interval.
2. **Evidence status:** `improved`, `harmed`, `inconclusive`, or `no_verdict` after validity and diagnostic rules are applied.

The rule order is:

| Condition | Behavior |
| --- | --- |
| Invalid data, invalid policy, missing required inputs, violated support, unsupported estimand, or failed primary computation | No verdict. Explain the exact reason. |
| Insufficient information under the configured heuristics; unqualified policy mismatch; unknown identification assumptions needed for a causal claim | No reliable verdict. Show estimates as qualified descriptive evidence. |
| Required interval unavailable or contains zero | Inconclusive. |
| Valid qualified analysis with primary lower endpoint above zero | Evidence of improvement under the stated assumptions. |
| Valid qualified analysis with primary upper endpoint below zero | Evidence of harm under the stated assumptions. |

The labels are summaries of the named analysis, not deployment recommendations or guarantees. Include their assumptions beside the verdict. Configured ESS/click/share thresholds are engineering heuristics and must be visible under Details. Show thresholds and actual measurements; never present them as published universal cutoffs.

Switch-DR, SNIPW, and the formal lower bound can strengthen the discussion or reveal instability, but do not silently replace DR after seeing which result looks best. Version 1 keeps DR fixed and exposes no automatic or interactive primary-method selector. A later user-requested methodological change requires an explicit design decision, updated schema/config contracts, and a new analysis; it must not silently reinterpret an existing report.

## 5. Sensitivity presentation

Use the title **Sensitivity to a specified hidden-confounding model**. Explain Lambda=1 as the nominal propensity model, larger Lambda as a wider allowed odds distortion, and the envelope as an empirical sensitivity range. It is not a 95% confidence interval.

Identify the method as the binary globally normalized MSM objective. Its nominal value can differ from DR; do not draw the sensitivity curve through the DR point merely for visual consistency. For improvement, show the first grid interval where the lower envelope reaches zero; for harm, show the analogous upper-envelope threshold. An already unsupported nominal claim has a tipping level of 1. No crossing within the tested grid is displayed as `greater than [maximum]`, never as infinite robustness.

For OBD, show **Not supported for this multi-action setting** with the reason. The UI must not call a binary solver on multi-action data.

## 6. Uncertainty and benchmarks

Every plot and table identifies the target quantity and unit. The real-data panel says **Observed on-policy reference** with its interval and cohort; it never says exact ground truth. A reconstructed BTS policy includes an **approximate reconstruction** note and recorded stability/mismatch diagnostics.

Fixed-nuisance bootstrap results say that fitted predictions and policy reconstruction were held fixed. Coverage-study graphs show seed count, failed runs, and uncertainty in measured coverage. A two-seed smoke artifact is visibly marked for pipeline checks only.

## 7. Runtime and state behavior

- Do not rerun experiments on every widget change. Use an explicit Run button, configuration validation, and a clear progress state.
- Freeze displayed result metadata to the config that produced it. If controls change, show "Settings changed; run again to update results."
- Cache by normalized full configuration, source identities, code version, and method version. Show cached run timestamp and seed.
- Default to bounded work. Explain when a requested row count/bootstrap/seed grid is a larger benchmark and show progress per unit.
- A missing OBD directory gives setup guidance and source links while preserving access to the synthetic demo.
- Show errors without discarding the last successful run. Errors never produce green success or a fabricated number.

## 8. Verdict card

Export a self-contained HTML report using local styling and embedded/generated images. It should print legibly, ideally on one page for the headline card with a linked or appended methods section. A PDF export is optional after HTML works; it is not required to install a browser merely for the first demo.

Required contents: run ID/time, scenario/source, estimand/population/window, target/reference, naive gap, main OPE effect and interval, selected estimator, benchmark label, ESS/max weight, support status, sensitivity status and tipping bracket, provenance, and the most material limitations. Add a small estimator comparison table and a reproducibility command. No tracking pixels, remote fonts, or external scripts are needed.

## 9. Acceptance

Check synthetic and real-data-unavailable screens, a normal estimate, a negative result, an interval crossing zero, support failure, sparse rewards, unavailable sensitivity, and stale settings. Verify accessible labels, readable units, keyboard focus, and status text independent of color. Compare rendered values with `run.json`; UI formatting must not change their meaning. Take screenshots for development verification if the local tooling allows it, but numerical tests remain the authority for values.

# Experiment and conclusion journal

## Initial state

No application experiment has run. The fixtures are analytical examples, not measured benchmark results. This journal will preserve the predeclared design and actual findings of baseline studies, stress tests, coverage studies, and novelty candidates.

## Design record: write before final evaluation

```text
Experiment ID and timestamp/timezone:
Related requirement / novelty candidate:
Question and hypothesis:
Method and unchanged baseline:
Estimand, population, reward unit, and eligible cohort:
Dataset source/checksum and scenario/configuration:
Development/tuning data and frozen final-evaluation data/seeds:
Metrics and direction of desired improvement:
Primary analysis and meaningful comparison criterion:
Secondary metrics / exploratory analyses:
Planned workload and resource limits:
Command or reproducible invocation:
Known assumptions and possible failure conditions:
Code revision / dependency identity:
```

## Outcome record: append after execution

```text
Experiment ID:
Actual run command, configuration, seeds, start/end time:
Execution status: completed | partial | failed | blocked
Attempted / successful / failed replication counts:
Artifacts and run IDs:
Observed metrics with uncertainty where appropriate:
Baseline comparison and ablations:
Unexpected findings / failures:
Implementation validity checks:
Hypothesis conclusion: supported | not_supported | inconclusive
Scope of that conclusion:
Limitations, possible confounding, and remaining uncertainty:
Decision: keep | revise | reject | investigate_further
Related implementation attempt and commit:
```

## Rules

Freeze the final comparison before seeing final-evaluation outcomes. Do not tune on oracle evaluation truth or select favorable seeds. Development experiments can inform the next hypothesis, but record the separation and retain the previous results. Preserve all failed runs in summaries and specify the denominator of every coverage/error rate.

A negative scientific result can be a correct implementation and a useful finding. State both conclusions. Do not infer originality from measured improvement alone; link the prior-work analysis in `docs/NOVELTY_AND_ABLATIONS.md`.

## Experiments

No experiment entries yet.
## 1 • 2026-12-12T13:49:42+05:30
Development smoke, seed 2026. artifacts/slice/evaluation/comparison.csv shows observed +3.75 pp and before IPW −1.0875 pp. One pipeline check only. Next test DR arithmetic and average behavior over 10 development seeds 100–109, smoke settings.
## 2 • 2026-12-12T13:51:09+05:30
Development 10/10 smoke seeds 100–109 via generate → cross_fit → scores, tau 10. DR uplift in seed order −.003809, −.011076, −.003264, −.009121, −.007044, −.012888, −.014156, −.003173, −.014787, −.005770. Mean −.008509 against −.0072. Direction consistent, small pilot cannot certify calibration. Next preliminary percentile coverage on same seeds, 50 draws.
## 3 • 2026-12-12T13:53:21+05:30
Preliminary DR intervals via infer on configs/smoke.yaml seeds 100–109. 9/10 covered (108 missed), 50 draws only. Not final evidence. OBD comparison registered for configs/obd.yaml both directions, no selection, descriptive sample only. Compare target estimates with opposite arm and flag sparse rewards and reconstruction mismatch.
## 4 • 2026-12-12T13:55:19+05:30
OBD sample 8cbd5fa4558b7ad2ba4781546d6604e4cc3e07c4, campaign all position 0, 2019-11-24 through 30 UTC. artifacts/obd/*/{audit,run}.json. Random→BTS 3321 rows 13 clicks DR target .001618 vs observed .003274, uplift −.230 pp, ESS 642. BTS→Random 3360 rows 11 clicks .004122 vs .003914, uplift +.085 pp, ESS 85 and partial support. Both no verdict. Frozen 100000-draw table seeds 12345 and 959183449 differ at most .00171. Item 49 logged .0031–.95424 versus frozen .00789, no single table can match all observations. Approximate benchmark only. Next test calibrated MSM containment in independent confounded and Simpson replicates.
## 5 • 2026-12-12T13:57:20+05:30
20/20 Simpson and confounding draws (100–109 each) contained empirical oracle objectives and weights. Seed 2026 artifacts/simpson/calibration.json has nominal normalized uplift −.009733, distinct from DR −.009142. Population coverage assessed separately in stage 7.
## 6 • 2026-12-12T13:57:47+05:30
Demo configs/simpson.yaml seed 2026 observed +2.97 pp, DR −0.914 pp [−1.266, −0.559] fixed 500, harm sensitivity bracket [1.5,2]. Smoke countercheck benchmark --config configs/smoke.yaml --output artifacts/smoke 2/2 succeeded.
B01 registration before full study. countercheck benchmark --config configs/coverage.yaml --output artifacts/coverage. All seven declared scenarios seeds 0–99, 20000 rows per period, 500 paired draws, one CPU thread, retain failures. Development used smaller smoke and 100–109 pilots. DR primary, Switch threshold 10. Expect lower DR or SNIPW uplift RMSE than naive where matched and 90–100% empirical DR coverage under identification. Wilson 95% limits, signed bias and absolute errors, relative error only |truth|≥.001. Compare paired full logistic against action-only, diagnostic oracle weights against confounded DR, MSM empirical containment and population inclusion, lower bound failure and abstentions. Cross-scenario seeds shared, no independent pooling.
## 7 • 2026-12-12T14:01:58+05:30
B01 completed 700/700 across configs/coverage.yaml after resume, no failed seeds. Source 2b740d64f1f386a17936d4a60a65e5c411a110753444eaae5ba69ca48bff18af. artifacts/coverage/{runs.csv,metrics.csv,checks.csv,summary.json,failures.json,attempts/} and docs/FINAL_REPORT.md contain seed results, Wilson intervals and comparisons. DR uplift covered 97 Simpson, 97 drift, 92 poor overlap, 92 rare, 99 action-only, 96 replay, 0 confounded per 100. DR and SNIPW beat naive RMSE for 3/4 eligible comparisons, both lost for rare. Empirical MSM containment 700/700, population 100/100 for hidden bias and 0/600 at Lambda 1. No formal lower-bound violations among 600 eligible. Hypothesis partially supported. Frozen headline unchanged.
C01 development 2026-12-12T14:02:44+05:30 • Compare interval-only versus unchanged DR gate on valid Simpson and poor overlap. python scripts/ablation.py pilot seeds 300–303 for cost and correctness only. Test paired risk and retained decisions. No tuning.
## C01 v1 • preregistration
Registered 2026-12-12T14:03:15+05:30

Evaluation contribution for R08/R19/R26. Pilot 300–303 finished 4/4 in 0.76 s with one suppressed wrong sign. Those seeds and inspected baseline runs are excluded. No tuning. Run python scripts/ablation.py final at a9e32f9 plus script e9e4e2257823b7c62142664b4b903d3835333d78edd5206b5568899f51eeb841. One thread, expected below 1 GiB and two minutes, stop at 100 attempts. Use unchanged configs/simpson.yaml (400–449) and configs/overlap.yaml (450–499), each 20000 per period with 500 fixed-nuisance draws. Preserve all seeds including failures under artifacts/ablation/final.

For before-population target minus reference, compare the same fixed DR sign from the paired 95% interval against that sign after applying existing ESS, concentration and click thresholds. Both require valid support. Only the decision gate changes. Oracle enters after decisions. Hypothesis for this equal mix is at least two fewer wrong claims per 100 attempts while losing at most ten decisions per 100 and retaining some decisions within each scenario. Report wrong claims per attempt and per decision (undefined for zero decisions), abstention, failure and decision counts. Failures stay in the attempted denominator and count separately. Since gating can only remove claims, use paired indicators for prevented errors and lost decisions, with descriptive Wilson 95% limits by scenario and approximate pooled limits for the fixed mix. The joint criterion is descriptive.
## 8 • 2026-12-12T14:04:00+05:30
C01 v1 final seeds 400–499, 100 completed 0 failed, artifacts/ablation/final/{pairs,summary,spec}.json. Interval-only 0 wrong/67 decisions, gated 0 wrong/47, 20 correct claims withheld. Zero poor-overlap decisions after gating. Prevented rate 0% (Wilson 0–3.7%), lost 20% (13.3–28.9%). Negative finding against registered criterion. Pilot benefit did not recur. No change to DR or thresholds.
## 9 • 2026-12-12T14:07:03+05:30
Scoped offline reruns used seed 2026. Chrome changed heavy share from .20 to .25, observed +2.60 pp and DR −.97 pp, identical cached run. Official sample reruns under Landlock retained no-verdict status. These are operational checks only, excluded from B01 and C01.

## F01 • 2026-12-12T14:53:00+05:30 • before full outcome evaluation
Test whether larger samples narrow paired DR intervals and improve absolute agreement with the concurrent opposite-arm mean. Compare all campaign with the existing sample and a timed replication. Evaluate men and women separately as extensions. Use both directions, common inclusive time intersection per campaign, first position, all eligible rows, same day folds, 500 six-hour block draws, seed, diagnostics and frozen OBP protocol as configs/obd.yaml. Track resource usage, ESS, clicks, verdicts, mismatch and failed runs. Opposite-arm means are noisy, policy mismatch and support can persist. No tuning on results.

## F01 results • 2026-12-12T15:00:00+05:30
Seed 2026, both directions completed on sample and three full campaigns. Archive 1.0 has 26,892,285 rows by validated parse and wc -l excluding headers, 189,116 more than Table 1 in all/BTS. Reason unknown. All 8,962,550 eligible first-slot rows used, 50,311 clicks. For Random → frozen BTS then BTS → Random, sample DR effects −0.2297/+0.0848 pp changed to +0.0893/−0.1428 pp on full all. Widths 0.2856/0.8345 fell to 0.0986/0.0660 pp. Absolute opposite-arm gaps 0.1656/0.0207 fell to 0.0508/0.0026 pp. Men +0.0455/−0.1706 pp and women +0.1594/−0.1706 pp. No reliable verdict in any full direction. Click floor passed but frozen probabilities mismatched and reverse support was partial with ESS ratios below 5%. Narrower intervals and better agreement observed for all, without establishing causal accuracy or general safety.
See docs/FULL_OBD.md and artifacts/full-study/{comparison.csv,resources.csv,CounterCheck-Full-OBD.pdf}. Per-direction provenance, seeds, folds, checksums, predictions and individual estimates under artifacts/full-study/{sample,all,men,women}/{random_to_bts,bts_to_random}. Rerun sample estimates, diagnostics, benchmarks and decisions matched original exactly.

## C02 v1 • 2026-12-12T15:12:30+05:30 • registration before final outcomes
See docs/NOVELTY_AND_ABLATIONS.md for frozen hashes, comparator formulas and stop rule. Pilot 14/14 in 2.32 s excluded. Test C02 signed shrinkage vs DR for exact before-population uplift, 300 poor-overlap seeds 10000–10299. Require ≥10% observed lower RMSE and paired 95% upper difference <0 with no failures. Bootstrap 10,000 seed draws. Six secondary scenarios, 100 seeds each starting 11000 through 16000 in steps of 1000. Same predictions for nine methods. No selection, replacement or verdict changes. F01 reused separately for exploratory agreement only. Run scripts/contrast_study.py final and obd, single thread.

## C02 v1 results • 2026-12-12T15:15:45+05:30
All 900 fresh attempts completed, zero failures. Seeds 10000–10299 then 11000–11099, 12000–12099, 13000–13099, 14000–14099, 15000–15099, 16000–16099. No protocol changes or excluded attempts. Poor-overlap RMSE 0.97866 vs DR 1.32919 pp, 26.37% reduction. Paired difference −0.35052 pp [−0.53033, −0.17535]. Primary criterion met. Bias +0.58837 vs −0.14004 pp. DM 0.97365 and Switch-DR 0.97360 slightly lower RMSE. Under misspecification IPW 0.20972 beat C02 0.23740. No substantial improvement for hidden bias. Equally weighted F01 gap 0.040483 pp vs DRos 0.040484 and DR 0.041388. Men’s BTS → Random worsened vs DR. Existing six no-verdict outcomes stand. See artifacts/c02/final/{spec,summary,resources}.json, per-seed JSON, metrics.csv, obd/comparison.csv and docs/NOVELTY_AND_ABLATIONS.md.

## C02 model ablation registration • 2026-12-16T00:37:11+05:30

Evaluation extension of C02 v1 above and Su et al. shrinkage. Base 14eb729, scripts/c02_models.py SHA256 7aed22ae616a4220f0d72e5b1724e119e10bb87e659042b1a1b15e96126470bc. Does a regularized logistic interaction fit stabilize predictions in sparse cells enough to lower C02 RMSE versus LightGBM C02 by ≥10%? Require paired percentile 95% upper RMSE difference below zero and zero failures. Primary configs/overlap.yaml, seeds 21000–21099, exact before-population immediate uplift. Secondary reverse reward columns 22000–22099 and moderate overlap strength 4 on 23000–23099. Both models, same logs and folds, all nine methods as above. Compare bias and MAE too. Resample seeds jointly 10,000 times with first seed + 50000 per case. No tuning, replacements or changes to DR. Pilot two preceding seeds per case excluded, 6/6 in 4.98 s including startup. Budget 5 minutes, one CPU thread per fit. Stop after 300 attempts. Run .venv/bin/python scripts/c02_models.py final and retain failures under artifacts/c02/models/final. Exact reruns resume.

## C02 model results • 2026-12-16T00:39:47+05:30

300/300 complete, zero errors, 117.369 s. All registered seed ranges retained in artifacts/c02/models/final/{case}-{seed}.json with spec.json and summary.json. Primary hypothesis failed. Logistic minus LightGBM C02 RMSE +0.06168 pp [−0.14359, +0.26606], 6.51% worse. Reversed −0.92795 [−1.34883, −0.48045], moderate −0.11648 [−0.15886, −0.07476] pp. Secondary descriptive improvements only. Logistic DM beat logistic C02 on reversed and logistic DRos beat it on moderate. No change to primary DR or deployment verdicts.

## C01 uncertainty extension and F01 audit registration • 2026-12-16T00:45:36+05:30

Extend the C01 diagnostic comparison with a sampling-aware outer region for binary uplift. Closest related work is Dorn and Guo's MSM sensitivity analysis. Use exact Bonferroni binomial limits with odds constraints instead of quantile estimation. This is a calibration study. The known simulator requires Λ≈15.28, so prespecify 16 for the primary stress test, and 1, 2, 8 as controls. No per-seed oracle selection. Compare with ordinary paired 500-draw DR on the same 20,000 before decisions per seed. Require ≥90/100 covered and zero failures under configs/confounding.yaml 31000–31099 at 16. Report mean widths, Wilson intervals and wrong signs among all and sign-definite intervals. No utility claim if always ambiguous. Control configs/simpson.yaml 32000–32099. Keep DR and verdicts unchanged. Pilot 30998–30999 and 31998–31999 excluded, 4/4 in 4.71 s. CPU budget five minutes. Stop after 200 attempts. Run .venv/bin/python scripts/confounding_check.py final under artifacts/c01/confounding/final. Preserve failures, no replacements.

F01 exploratory reuse of all three previously examined first-position BTS cohorts. Test a one-minute lag histogram of action counts smoothed with 10 frozen-policy pseudocounts vs frozen prior for predicting logged factual propensities. Empty previous minute uses frozen prior. Compare row-weighted MAE, maximum error and fraction beyond 0.005 per campaign. No rewards, no fitting on current minute, no revision of decisions or historical equivalence claims.

## F01 follow-up • 2026-12-16T00:46:45+05:30

The registered count forecast reduced mean error in each campaign but left 87–92% outside tolerance. Exploratory second diagnostic on the same already examined cohorts. For each minute, use only the prior UTC minute's observed propensity means per item. Complete unobserved items with remaining mass proportional to the frozen prior. Normalize observed mass if it exhausts the budget or all actions are seen. Empty minute returns the prior. Same metrics, no rewards. This completion may assign zero probability and cannot establish support or historical identity.

## C01 and F01 follow-up results • 2026-12-16T00:48:30+05:30

C01 ran 200/200 in 92.85 s, no failures or replacements. Under hidden bias DR covered 0/100 and the separate Λ 16 outer region covered 100/100 but averaged 49.6858 pp wide and gave zero directions. Simpson DR 97/100 and Λ 1 region 100/100 with 77 directions. See docs/NOVELTY_AND_ABLATIONS.md and artifacts/c01/confounding/final/{spec,summary}.json and individual scenario-seed records. Coverage criterion met, no useful direction established under hidden selection.
F01 3/3 cohorts completed both forecasts. Frozen → count → completion factual MAE was .13549 → .04174 → .01973 all, .11813 → .05975 → .01134 men, .16844 → .04804 → .01753 women. Exact policy mismatch persists. See docs/FULL_OBD.md and artifacts/full-study/{history,completion}/{spec,all,men,women}.json. Neither study changes verdicts.

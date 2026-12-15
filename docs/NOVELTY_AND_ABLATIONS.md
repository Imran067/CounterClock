# Evidence for differentiation

The [baseline report](FINAL_REPORT.md) documents all four submitted features. The ordered decomposition is accounting on synthetic expectations. Both OBD sample directions have empirical references and withheld verdicts. Coverage varies sharply with assumptions. The tipping point uses shared normalized binary weights and carries no sampling guarantee. Together these are engineering integration and reproducible evaluation.

## Primary review, 12 December 2026

- [Dudík, Langford and Li, sections 2–4](https://arxiv.org/pdf/1103.4601) describe the importance correction and how nuisance errors interact in bias. Small probabilities can inflate variance. C01 leaves this estimator unchanged.
- [Thomas et al., theorem 1 and threshold selection](https://psthomas.com/papers/Thomas2015.pdf) motivate prespecification and separating pilot data for bounds. C01 asks about a heuristic decision on a bootstrap interval and makes no theorem claim.
- [Geifman and El-Yaniv, section 2 and risk–coverage analysis](https://arxiv.org/pdf/1705.08500) relate error among accepted classifications to acceptance probability. This is the closest framing reviewed. Here one decision is a replicated policy comparison. We use no learned rejection function and claim no classification guarantee.

This targeted reading does not establish precedence over the OPE or selective inference literature. One candidate was chosen for a directly testable claim about the existing interface. No second candidate or new estimator is proposed.

## C01 v1 • preregistration
Registered 2026-12-12T14:03:15+05:30

Evaluation contribution for R08/R19/R26. Pilot 300–303 finished 4/4 in 0.76 s with one suppressed wrong sign. Those seeds and inspected baseline runs are excluded. No tuning. Run python scripts/ablation.py final at a9e32f9 plus script e9e4e2257823b7c62142664b4b903d3835333d78edd5206b5568899f51eeb841. One thread, expected below 1 GiB and two minutes, stop at 100 attempts. Use unchanged configs/simpson.yaml (400–449) and configs/overlap.yaml (450–499), each 20000 per period with 500 fixed-nuisance draws. Preserve all seeds including failures under artifacts/ablation/final.

For before-population target minus reference, compare the same fixed DR sign from the paired 95% interval against that sign after applying existing ESS, concentration and click thresholds. Both require valid support. Only the decision gate changes. Oracle enters after decisions. Hypothesis for this equal mix is at least two fewer wrong claims per 100 attempts while losing at most ten decisions per 100 and retaining some decisions within each scenario. Report wrong claims per attempt and per decision (undefined for zero decisions), abstention, failure and decision counts. Failures stay in the attempted denominator and count separately. Since gating can only remove claims, use paired indicators for prevented errors and lost decisions, with descriptive Wilson 95% limits by scenario and approximate pooled limits for the fixed mix. The joint criterion is descriptive.

## Execution and negative finding

[Final results](../artifacts/ablation/final/summary.json) and [paired outcomes](../artifacts/ablation/final/pairs.json) cover 100/100 attempts, 18 seconds, peak process RSS 457448 KiB. Both rules made zero wrong claims per 100 and zero errors among their 67 and 47 decisions, respectively. Abstentions rose from 33 to 53. The paired prevented fraction was 0% (approximate Wilson 0–3.7%), and lost decisions were 20% (13.3–28.9%).

Both rules retained 47/50 decisions on Simpson. The gate removed all 20 decisions on poor overlap (40% lost, Wilson 27.6–53.8%). Conditional error there is undefined for the gated rule. **The hypothesis failed.** The analytical and software checks worked. The pilot advantage did not recur. Both scenarios have negative effects, and the fixed equal mixture cannot represent deployment frequencies. Retain the predefined caution as a heuristic with an observed cost. No safety improvement, general superiority or research originality has been demonstrated.

## C02 v1 • signed contrast shrinkage • follow-up registration

Registered 2026-12-12T15:12:30+05:30 after C01 and F01. C01 was the only candidate in the original study. This user-requested follow-up uses the second candidate slot. This is a proposed adaptation and evaluation contribution. Originality has not been established.

### Method and related work reviewed on 12 December 2026

[Su et al., ICML 2020, pp. 4–5](https://proceedings.mlr.press/v119/su20a/su20a.pdf) derive optimistic and pessimistic shrinkage of single-policy weights and also discuss signed coefficients for combinatorial actions. [OBP source, SelfNormalizedDoublyRobust](https://zr-obp.readthedocs.io/en/latest/_modules/obp/ope/estimators.html#SelfNormalizedDoublyRobust) divides the residual correction by mean importance weight. See the earlier DR review. These are the closest approaches checked. This bounded review does not rule out equivalent contrasts.

Let b be the difference of cross-fitted policy reward predictions, e the factual reward residual and d the target minus reference importance weight. DR averages b + d e. C02 changes only d to g(d) = n d / (n + d²), using n source rows. We apply the optimistic map once to the paired difference. The separate DRos comparator subtracts g(reference weight) from g(target weight). DRps clips each weight at √n and SNDR normalizes each by its sample mean. These are fixed settings, with no hyperparameter search or guarantee of optimal tuning. For OBD use factual prediction and coefficient 1 for the observed logger, so its unmodified score equals its reward. Keep the factual reference exact for all single-policy comparators. C02 estimates the contrast directly. Add the source mean for its implied target rate.

The map minimizes (z − d)² + d² z²/n over scalar z by differentiation. This is a penalty choice, not an MSE theorem. It preserves sign, changes sign on policy reversal, vanishes at equality and caps the absolute coefficient at √n/2. For fixed bounded weights it approaches d. The expected change is E[(g(d) − d)e], which can introduce bias if predictions are wrong. Support, identification and correct logging remain necessary. No new interval or decision procedure is proposed.

### Frozen design

At base 3d7360c, scripts/contrast_study.py SHA-256 19b123376d2f53a112129d5a2e000a72a47e37f18962dc64266bdddfb321e022 and package plus lock hash 12166352968c92ce2e49669ce6a5e8abd09c8604c821c1242e6afd4b4a5c9d18. Input hashes in artifacts/c02/pilot/spec.json. Pilot 2 seeds per scenario (700+10j and next) completed 14/14 in 2.32 s with 231296 KiB peak. No tuning. Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/contrast_study.py final on local CPU. Budget 10 minutes and 2 GiB expected. Stop at 900 attempts. Resume exact specifications only. Save each success or failure, no replacement. Any failure blocks a positive primary conclusion.

Use j = 0…6 in order overlap, simpson, misspecified, rare_rewards, confounding, replay and drift, unchanged configs with seeds starting 10000+1000j. Use 300 seeds for overlap and 100 for each other case. Each seed generates 20,000 rows per period. Score immediate before-population target minus reference only, using the same three-fold predictions across methods. Reveal population truth only after estimates are fixed. Primary hypothesis requires at least 10% observed RMSE reduction versus DR on overlap AND upper endpoint below zero for the paired 95% percentile interval on C02 minus DR RMSE (10,000 resamples of whole seeds, RNG 81000+j). This does not certify a 10% lower confidence bound. Report bias, MAE, RMSE, failures and all comparator differences per scenario. Secondary comparisons are descriptive, without multiplicity adjustment. No decisions, abstention rates or per-run coverage claims. Keep DR primary in CounterCheck. Reusing all six previously inspected F01 score tables via the obd phase is exploratory only. Report equally weighted absolute gaps to the opposite arm, without promoting any winner.

### C02 results • 900 completed, zero failed

The registered poor-overlap comparison met both criteria. C02 reduced RMSE by **26.37%** relative to DR. The paired difference was −0.3505 pp with a 95% bootstrap interval of [−0.5303, −0.1753] pp. MAE moved from 0.8316 to 0.7325 pp. Signed bias moved from −0.1400 to +0.5884 pp. The lower squared error came with larger absolute bias. Switch-DR and DM each had slightly lower RMSE than C02. Their paired differences from C02 included zero.

RMSE in percentage points, lower is better. SNDR is self-normalized DR. DRps caps large corrections and DRos shrinks them smoothly. C02 applies the smooth map to the signed weight difference.

| Scenario | DM | IPW | SNIPW | DR | Switch-DR | SNDR | DRps | DRos | C02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| confounding | 2.41438 | 2.41474 | 2.41294 | 2.41494 | 2.41494 | 2.41494 | 2.41494 | 2.41494 | 2.41494 |
| drift | 0.17683 | 0.17827 | 0.17657 | 0.17629 | 0.17629 | 0.17629 | 0.17629 | 0.17629 | 0.17629 |
| misspecified | 3.14169 | 0.20972 | 0.21199 | 0.24404 | 3.65403 | 0.21182 | 0.24404 | 0.24196 | 0.23740 |
| overlap | 0.97365 | 1.28611 | 1.32553 | 1.32919 | 0.97360 | 1.37102 | 0.98747 | 0.99424 | 0.97866 |
| rare_rewards | 0.05227 | 0.05240 | 0.05245 | 0.05230 | 0.05230 | 0.05230 | 0.05230 | 0.05230 | 0.05230 |
| replay | 0.11467 | 0.11811 | 0.11772 | 0.11468 | 0.11468 | 0.11468 | 0.11468 | 0.11468 | 0.11468 |
| simpson | 0.15778 | 0.16326 | 0.16325 | 0.15802 | 0.15802 | 0.15802 | 0.15802 | 0.15802 | 0.15802 |

Compared with separate DRos on poor overlap, C02 reduced RMSE by 0.0156 pp (descriptive paired interval −0.0251 to −0.0055). The gain over DR was small under misspecification, where IPW was better. Five other settings showed negligible change at the displayed precision. Hidden selection still produced about 2.41 pp RMSE. Drift affects the later period only. Its before-period distribution is identical to Simpson, and independent seeds explain the numerical differences.

### Exploratory full-release agreement

Average absolute gaps to opposite-arm rates, with equal weight per comparison in pp.

| Method | Gap |
|---|---:|
| c02 | 0.040483 |
| dros | 0.040484 |
| drps | 0.040619 |
| sndr | 0.041252 |
| dr | 0.041388 |
| snipw | 0.041909 |
| ipw | 0.042306 |
| switch_dr | 0.054568 |
| dm | 0.063065 |

The apparent separation between C02 and DRos is about one millionth of a percentage point. In men’s BTS → Random, C02 widened the gap from DR’s 0.01595 to 0.02879 pp. No superiority follows from these descriptive comparisons. All six original decisions remain withheld. No independent deployment study, per-run uncertainty validation for C02 or universal safety claim is implied.

[Reproduction commands](../README.md#compare-nine-estimators) generate artifacts/c02. The final folder contains a specification, individual attempts, summary and resources. The report script recomputes RMSE, MAE and bias before exporting metrics.csv and CounterCheck-C02.pdf. The OBD folder contains all 54 method-by-direction records. The raw data and generated results stay local.

## C02 model ablation registration • 2026-12-16T00:37:11+05:30

Evaluation extension of C02 v1 above and Su et al. shrinkage. Base 14eb729, scripts/c02_models.py SHA256 7aed22ae616a4220f0d72e5b1724e119e10bb87e659042b1a1b15e96126470bc. Does a regularized logistic interaction fit stabilize predictions in sparse cells enough to lower C02 RMSE versus LightGBM C02 by ≥10%? Require paired percentile 95% upper RMSE difference below zero and zero failures. Primary configs/overlap.yaml, seeds 21000–21099, exact before-population immediate uplift. Secondary reverse reward columns 22000–22099 and moderate overlap strength 4 on 23000–23099. Both models, same logs and folds, all nine methods as above. Compare bias and MAE too. Resample seeds jointly 10,000 times with first seed + 50000 per case. No tuning, replacements or changes to DR. Pilot two preceding seeds per case excluded, 6/6 in 4.98 s including startup. Budget 5 minutes, one CPU thread per fit. Stop after 300 attempts. Run .venv/bin/python scripts/c02_models.py final and retain failures under artifacts/c02/models/final. Exact reruns resume.

### Does changing the reward model help?

All 300 paired attempts completed in 117.37 seconds. Each used 20,000 before rows, three shared folds and fixed policies. The model change replaces trees with regularized logistic regression on action, segment and their interaction. RMSE, bias, mean absolute error and paired intervals below are in percentage points. Each interval describes logistic minus LightGBM C02 RMSE across simulations. It does not quantify uncertainty in a single policy effect.

| Scenario | LightGBM DR RMSE | LightGBM C02 RMSE | Logistic C02 RMSE | Paired 95% interval | Bias, trees → logistic | MAE, trees → logistic |
|---|---:|---:|---:|---:|---:|---:|
| Weak overlap | 1.45756 | 0.94692 | 1.00860 | −0.14359 to +0.26606 | +0.53009 → +0.70916 | 0.65988 → 0.84366 |
| Reversed rewards | 2.19832 | 1.59788 | 0.66993 | −1.34883 to −0.48045 | +0.06174 → +0.05350 | 0.98758 → 0.55183 |
| Moderate overlap | 0.66158 | 0.63014 | 0.51366 | −0.15886 to −0.07476 | +0.18485 → +0.22122 | 0.50227 → 0.41104 |

The primary criterion failed. RMSE rose 6.51% and the interval included zero. Reversing the two action reward columns changed the effect from −0.72 to +0.72 pp while preserving assignment probabilities. Logistic C02 had 58.07% lower RMSE there, although logistic DM reached 0.62854 pp. At moderate overlap the reduction was 18.48%, with higher absolute bias, and logistic DRos reached 0.48065 pp. Secondary comparisons are descriptive without multiplicity adjustment. Dependence on the reward surface makes an automatic model switch hard to justify. There is no new estimator or real-data improvement claim. The complete 18 combinations per scenario are in artifacts/c02/models/final/summary.json.

## C01 uncertainty extension and F01 audit registration • 2026-12-16T00:45:36+05:30

Extend the C01 diagnostic comparison with a sampling-aware outer region for binary uplift. Closest related work is Dorn and Guo's MSM sensitivity analysis. Use exact Bonferroni binomial limits with odds constraints instead of quantile estimation. This is a calibration study. The known simulator requires Λ≈15.28, so prespecify 16 for the primary stress test, and 1, 2, 8 as controls. No per-seed oracle selection. Compare with ordinary paired 500-draw DR on the same 20,000 before decisions per seed. Require ≥90/100 covered and zero failures under configs/confounding.yaml 31000–31099 at 16. Report mean widths, Wilson intervals and wrong signs among all and sign-definite intervals. No utility claim if always ambiguous. Control configs/simpson.yaml 32000–32099. Keep DR and verdicts unchanged. Pilot 30998–30999 and 31998–31999 excluded, 4/4 in 4.71 s. CPU budget five minutes. Stop after 200 attempts. Run .venv/bin/python scripts/confounding_check.py final under artifacts/c01/confounding/final. Preserve failures, no replacements.

F01 exploratory reuse of all three previously examined first-position BTS cohorts. Test a one-minute lag histogram of action counts smoothed with 10 frozen-policy pseudocounts vs frozen prior for predicting logged factual propensities. Empty previous minute uses frozen prior. Compare row-weighted MAE, maximum error and fraction beyond 0.005 per campaign. No rewards, no fitting on current minute, no revision of decisions or historical equivalence claims.

### C01 extension results and derivation

This diagnostic asks how much information remains once we allow hidden selection and sampling error together. It is separate from the globally normalized empirical sensitivity envelope. Assume independent identically distributed binary synthetic decisions, consistency, conditional exchangeability given the full latent state, positive support, constant known marginal action probabilities and fixed context-independent policies. Only the two registered presets are evaluated. The same odds distortion limit must hold for every latent state. Do not apply to OBD, estimated marginal probabilities or changing propensities.

For action a write p = P(A=a), q = P(Y=1 | A=a) and e for its latent assignment probability. The odds restriction gives l = p+(1−p)/Λ ≤ p/e ≤ h = p+(1−p)Λ. By conditioning on the latent state, E[Y(a)] = E[pY/e | A=a]. The same identity holds for 1−Y. Conditional on the action count, form an exact 97.5% Clopper–Pearson interval [L,U] for q, or [0,1] for no observations. Intersect the reward and complement constraints to get

    lower(a) = max(l L, 1 − h (1−L))
    upper(a) = min(h U, 1 − l (1−U))

Bonferroni gives simultaneous coverage of at least 95% for both action rates under the assumptions. Subtract the action-zero limits from opposite action-one limits and scale by the difference in fixed action-one probabilities, sorting endpoints for negative differences. This is a conservative outer confidence region for the population effect. It need not be sharp. It does not make the ordinary DR bootstrap valid or convert the existing sensitivity curve into a confidence interval. The design uses prior knowledge of this simulator to calibrate Λ. Real hidden bias cannot be read off the logs.

All 200 attempts succeeded. Each row represents 100 independent seeds. Width is mean upper minus lower in percentage points. Directions describe the raw interval excluding zero before any verdict gate. Wrong counts divide by 100 for unconditional rates and by the directional count for conditional rates. With no directions, conditional error is undefined.

| Scenario | Method | Covered / 100 (95% Wilson %) | Width | Directional | Wrong |
|---|---|---:|---:|---:|---:|
| Hidden | DR | 0 (0–3.7) | 0.7245 | 100 | 100 |
| Hidden | Λ 1 | 0 (0–3.7) | 1.1905 | 100 | 100 |
| Hidden | Λ 2 | 32 (23.7–41.7) | 5.7847 | 0 | 0 |
| Hidden | Λ 8 | 100 (96.3–100) | 26.4465 | 0 | 0 |
| Hidden | Λ 16 | 100 (96.3–100) | 49.6858 | 0 | 0 |
| Simpson | DR | 97 (91.5–99.0) | 0.6503 | 100 | 0 |
| Simpson | Λ 1 | 100 (96.3–100) | 1.0664 | 77 | 0 |
| Simpson | Λ 2 | 100 (96.3–100) | 3.6333 | 0 | 0 |
| Simpson | Λ 8 | 100 (96.3–100) | 15.6166 | 0 | 0 |
| Simpson | Λ 16 | 100 (96.3–100) | 31.0246 | 0 | 0 |

The primary coverage criterion passed at Λ 16. Even Λ 8 covered all observed effects despite excluding part of the generating mechanism. This illustrates why observed coverage cannot certify the odds assumption. The policy effect was −1.0044 pp in the hidden scenario. Every DR interval pointed the wrong way and the existing diagnostics withheld every verdict. In the Simpson control, all 100 DR verdicts indicated harm correctly. The new region sacrifices resolution. Its contribution is an auditable comparison of coverage against informativeness, with no claim of research priority. For the separate historical-policy analysis see [F01](FULL_OBD.md).

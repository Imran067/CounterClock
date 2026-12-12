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

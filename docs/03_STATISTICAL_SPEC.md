# Statistical specification

This is the implementation contract for CounterCheck's statistical core. Build these quantities as pure functions before connecting the UI. Equations use rewards, so larger is better. Choices introduced here are implementation decisions, not additional organizer requirements. Primary references appear at the end.

## 1. Define the question before estimating

Let `X` be observed context, `A` the logged action, `R` a reward in `[0,1]`, and `p` the probability with which the logger selected the observed action. A candidate policy is `pi_e(a|x)`; the comparison policy is `pi_ref(a|x)`. Both must be frozen independently of evaluation rewards.

For an explicitly named context distribution `P` and reward environment `q`, define

\[
V_{P,q}(\pi)=E_{X\sim P}\left[\sum_a\pi(a\mid X)q(X,a)\right],\qquad
\Delta_{P,q}=V_{P,q}(\pi_e)-V_{P,q}(\pi_{ref}).
\]

Every result records the population, time window, action space, position treatment, reference policy, reward units, and whether it estimates a **value** or an **uplift**. Never compare a target-policy value directly with a before/after difference.

Identification for standard OPE requires consistency, suitable independence or sampling assumptions, correctly logged/estimated propensities or a correct identifiable reward model for DR, and action support: whenever `pi_e(a|x)>0`, the logger must have positive probability for that action. A reward predictor cannot establish identification in an unsupported region.

Contextual-bandit OPE estimates an immediate reward under a fixed evaluation population. It does not establish how a deployed policy would change future users, long-term behavior, the market, or future context distributions.

### Truth and reference labels

- Synthetic primary evaluation uses the exact **population** value, obtained by summing over the simulator's finite context and hidden-state distribution. A sample-conditional oracle value can also be reported, with a different field and label.
- OBD's concurrent arm mean is an **empirical on-policy reference**, with sampling error. It is not exact ground truth.
- In a hidden-confounder experiment, the logger can depend on `U`, but `pi_ref` and `pi_e` here are fixed policies of observed `X`. The observed logger's mean is generally not the value of its marginal, `X`-only policy. Do not silently use one for the other.

## 2. Core estimators

For observation `i`, let

\[
w_i^\pi=\pi(A_i\mid X_i)/p_i,\quad
q_i^\pi=\sum_a\pi(a\mid X_i)\widehat q_{-k(i)}(X_i,a),\quad
q_i^A=\widehat q_{-k(i)}(X_i,A_i).
\]

`k(i)` is the held-out fold; the reward model and all its preprocessing were fitted without that fold. Use `float64` for estimator reductions.

| Estimator | Definition | Interpretation |
| --- | --- | --- |
| DM | `mean(q_pi)` | Model based; model error can bias the answer. |
| IPW / IPS | `mean(w * reward)` | Unnormalized; large weights can dominate. |
| SNIPW / SNIPS | `sum(w * reward) / sum(w)` | Ratio estimator; generally biased in finite samples. |
| DR | `mean(q_pi + w * (reward - q_action))` | Primary, preregistered estimator. |
| Switch-DR | `mean(q_pi + I(w <= tau) * w * (reward - q_action))` | Prespecified variance/bias tradeoff, not a proof of reliability. |

The DR definition follows Dudik, Langford, and Li; the Switch-DR convention matches OBP's estimator interface. Use a fixed configured `tau`, or choose it on a separate tuning split. Do not select it from evaluation truth or from whichever estimate gives the largest gain. `tau=0` equals DM, including rows with `w=0`; `tau=+infinity` equals DR. Switch-DR can be biased when the residual correction is removed. [R1, R2, R3]

Compute uplift using the same rows, reward predictions, and bootstrap draw for both policies. For DR its per-row contribution is

\[
z_i^\Delta=q_i^{\pi_e}-q_i^{\pi_{ref}}+
(w_i^{\pi_e}-w_i^{\pi_{ref}})(R_i-q_i^A).
\]

Use the corresponding estimator difference for other methods. For SNIPW, recompute both numerator/denominator ratios in every bootstrap replicate.

### Observed-logger reference mode

The fixed-policy comparison above uses `reference_kind="fixed_policy"` and requires the reference's probabilities for every candidate action. OBD may provide only the probability of the **observed** logger action. Support `reference_kind="observed_logger"` for that case: its reference value is `mean(R_i)` on the same evaluation rows, and uplift is the target OPE value minus that factual mean. For DR, the paired uplift score is `z_target_i - R_i`. Resample the target estimate and factual mean together. This estimates replacement of the observed logging mechanism in the declared population; it does not require inventing its full probability table. The opposite A/B arm's empirical target-policy validation reference is a separate object. Binary hidden-confounder sensitivity retains the fixed, observable-policy reference specified above; do not silently switch its estimand to this factual-logger mode.

### Invalid-input behavior

- Reject empty data, nonfinite numbers, negative probabilities, probability rows that do not sum to one within tolerance, mismatched action indexing, out-of-range actions, and observed propensities outside `(0,1]`.
- `sum(w)=0` means SNIPW and ESS are unavailable; it is not a numeric zero estimate. Return a structured reason.
- Do not silently floor propensities, replace missing probabilities with uniform probabilities, normalize invalid policy rows, or clip original weights.
- Do not clamp IPW/DR/Switch-DR estimates or bootstrap intervals to `[0,1]`. Finite-sample excursions are useful diagnostics. Keep raw statistical results; a chart may separately show the feasible population range.
- Missing support is a substantive failure. High ESS on observed rows does not prove support for unobserved actions.

### Replay baseline

Implement replay only in its supported setting: an independently randomized **uniform** logger and a deterministic target policy. Average rewards of rows where the logged action matches the target; report accepted count and acceptance rate. No accepted rows means unavailable. For stochastic target policies or nonuniform loggers, do not label a naive matching average as unbiased replay. A separately implemented rejection-sampling extension needs its own specification and tests.

Availability is quantity-specific. In `configs/replay.yaml`, the target is deterministic but the fixed reference policy is stochastic. Report the supported replay **target value**, set its replay `reference_value` and `uplift` to null, and explain that restricted replay cannot evaluate that stochastic reference. Leave uplift intervals unavailable for that method. The other estimators still supply their paired policy uplifts; do not invent a replay reference or silently change reference mode.

## 3. Reward models and information boundaries

Use a pooled model with context, action identity/features, and position when applicable. LightGBM is the intended primary model; retain a simple deterministic baseline for dependency or sparse-data fallback. One-hot action identity is acceptable in the binary simulator. Fit categorical vocabularies, encoders, imputers, and model selection on training folds only.

For the binary simulator, `family="logistic", feature_set="context_and_action"` must use an intercept, `X`, `A`, and the interaction `X*A`. The four-cell reward table is not generally representable by an additive-logit model with only `X` and `A`. `feature_set="action_only"` deliberately removes `X` and `X*A`. To demonstrate policy-value bias from this omission with constant target/reference policies, use a known context-dependent logger (for example `overlap_strength=2`, no hidden confounding), and compare against the full feature set on the same data. Under a context-independent randomized logger, an action-only model can recover the required marginal action means, so omitting context alone need not bias these constant policies' values. OBD's logistic fallback is a documented approximation; do not call it a correctly specified model merely because it includes context and action columns.

Start with three folds. Use seeded IID folds for independent synthetic observations. For real data, persist the fold map and document whether grouping or time blocking is available; observations from the same known cluster must stay together. A deployment-style temporal evaluation needs training data earlier than its test window. A retrospective blocked cross-fit that trains on later periods must be labeled retrospective and cannot demonstrate forecasting performance.

If a fold's labels contain only one class, use a training-fold-only smoothed constant predictor and record that fallback. Do not fail silently or use held-out rewards to set the constant. Evaluate all actions in bounded batches; never materialize a full `26M x 80 x positions` prediction tensor merely for convenience.

Prohibit oracle leakage:

1. Estimators receive observed `X`, `A`, `R`, provided propensity, target probabilities, reference probabilities, fold IDs, and out-of-fold predictions.
2. They do not receive simulator `U`, potential outcomes, true expected rewards, exact policy values, or future holdout-arm outcomes.
3. An evaluator, after estimation is frozen, joins oracle truth and computes errors.
4. The propensity source is labeled `known_logged`, `nominal_observed`, `estimated`, or `oracle_diagnostic`. Oracle diagnostic outputs never replace ordinary results.

The misspecification knob changes the fitted reward model or its feature set, not the simulator's truth. In a hidden-confounder setting, estimating `P(A|X)` accurately does not restore ignorability when both treatment and reward depend on missing `U`.

## 4. Diagnostics and verdicts

For each target and reference policy, compute

\[
ESS=(\sum_iw_i)^2/\sum_iw_i^2,\qquad
ESS_{ratio}=ESS/n,\qquad
share_{max}=\max_iw_i/\sum_iw_i.
\]

Also report weight quantiles, maximum weight, sum and mean weight, number of nonzero weights, observed action counts, reward counts, Switch-DR switched fraction, and propensity provenance. ESS is a weight concentration diagnostic; it is not an effective count of independent users and is not a validity certificate. DM itself has no importance-weight ESS; show the associated target-policy overlap diagnostic separately.

Use the primary DR uplift interval for the ordinary statistical direction. `interval.lower > 0` indicates estimated improvement; `interval.upper < 0` indicates estimated harm; otherwise the direction is inconclusive. Apply the separate data-validity and overlap gates configured in the project. A failed support check blocks a trusted verdict even if a model reports a positive number. Diagnostic thresholds are explicit engineering heuristics, not universal statistical cutoffs.

Do not choose the estimator nearest to oracle truth and call it the recommended estimator. DR is preregistered; show other estimators as comparisons. If the primary result is not defensible, show **No reliable verdict** with the actual reason. A sensitivity result is an additional, separately named check.

## 5. Before/after case and exact decomposition

Use the following hand-computable scenario for the main demonstration. There is no reward drift in this preset; only population mix changes.

| Quantity | Light users (`X=0`) | Heavy users (`X=1`) |
| --- | ---: | ---: |
| `q(X,A=0)` | 0.02 | 0.10 |
| `q(X,A=1)` | 0.01 | 0.08 |
| Before population | 0.80 | 0.20 |
| After population | 0.20 | 0.80 |

The reference policy takes action 1 with probability `0.20`; the target takes it with probability `0.80`, independently of user type. Before logs use the reference policy, so both actions have support. After observations use the target policy. Exact expected quantities are:

| Quantity | Reward probability | Display |
| --- | ---: | ---: |
| Reference value in before population | 0.0336 | 3.36% |
| Target value in before population | 0.0264 | 2.64% |
| Target value in after population | 0.0696 | 6.96% |
| Policy uplift at the before population | -0.0072 | -0.72 percentage points |
| Naive after minus before | +0.0360 | +3.60 percentage points |
| Composition contribution | +0.0432 | +4.32 percentage points |
| Drift contribution | 0 | 0 percentage points |

These are exact arithmetic fixture values. Generated Bernoulli samples fluctuate; never force every small sampled run to match the expected sign.

For a general synthetic case, write `F(P,pi,q)=V_(P,q)(pi)` and use this explicitly ordered decomposition:

\[
\begin{aligned}
D_{naive}&=F(P_1,\pi_1,q_1)-F(P_0,\pi_0,q_0),\\
D_{policy}&=F(P_0,\pi_1,q_0)-F(P_0,\pi_0,q_0),\\
D_{mix}&=F(P_1,\pi_1,q_0)-F(P_0,\pi_1,q_0),\\
D_{drift}&=F(P_1,\pi_1,q_1)-F(P_1,\pi_1,q_0).
\end{aligned}
\]

The last three terms sum exactly to the first. This is an ordered accounting decomposition, not a uniquely identified attribution: another order can allocate interactions differently. The exact terms use the simulator oracle and belong in the evaluation panel.

**Eligibility for the reported naive comparison:** generated before logs use the configured logger, while the fixed-policy estimand uses the separate reference policy. Expose the ordinary naive gap and the above decomposition as a matched comparison only when `overlap_strength=0`, `hidden_assignment_strength=0`, and `logger_action1_probability == reference_action1_probability`, with the after sample generated under the target policy. Otherwise set the standard `naive.status` to `unavailable`, `gap` and `decomposition` to null, and explain the logger/reference mismatch in `before_description`, `after_description`, and the run's diagnostic warnings. The primary fixed-policy OPE analysis remains available. A future extension may generate a separate before-reference rollout and label its provenance explicitly; it must not relabel the original logger mean as that reference. This rule prevents the overlap/confounding stress configurations from manufacturing a mismatched naive baseline. With hidden outcome variation, `q_t(x,a)` in `F` means the outcome expectation integrated over the declared hidden-state distribution.

On OBD, compare early Random and late BTS means with an aligned late-period A/B difference. The identity `naive_gap - late_AB_gap = late_Random_mean - early_Random_mean` describes the combined change in the Random arm. Do not split that observed change into exact composition and drift contributions without additional assumptions and modeling. The two A/B arms and all OPE estimates must use consistent campaign, positions, windows, and reward units.

## 6. Simulator stress cases

The primary simulator is binary and discrete so truth can be integrated exactly. `X in {0,1}`, `U in {0,1}`, and `U ~ Bernoulli(0.5)` independently of `X`. Let `b=logger_action1_probability`, default `0.2` and strictly between zero and one. For the general overlap/confounding preset define

\[
e_1(x,u)=\operatorname{sigmoid}(\operatorname{logit}(b)+s(2x-1)+h(2u-1)),
\qquad \bar e_1(x)=\tfrac12e_1(x,0)+\tfrac12e_1(x,1).
\]

Here `s=overlap_strength` changes overlap and `h=hidden_assignment_strength` changes the logger's dependence on hidden `U`. The learner in the confounded experiment receives `p_i=bar_e1(X_i)` for action 1 and `1-bar_e1(X_i)` for action 0. The diagnostic oracle uses `e1(X_i,U_i)` and its complement. Keep logger probabilities strictly inside `(0,1)` by bounded scenario parameters; reject overflow/underflow rather than repairing them invisibly. The separate `reference_action1_probability` and `target_action1_probability` define fixed intervention policies and may lie anywhere in `[0,1]`, including deterministic endpoints. The replay preset uses `b=0.5` and a deterministic target.

One implementable reward model is

\[
q_t(x,u,a)=\operatorname{sigmoid}\left(\operatorname{logit}(c\,q_{base}(x,a))+d_t+g(2u-1)\right).
\]

`q_base` is the table above. `c=reward_scale` multiplies each base probability **before** taking its logit; validate `0 < c*q_base[x,a] < 1` for every cell. `d_0=0`, `d_1=drift_log_odds_after`, and `g=hidden_outcome_strength`. With `c=1`, `b=0.2`, and `g=h=s=d_t=0`, the base scenario is recovered. Hidden confounding requires both `h != 0` and `g != 0`; changing only action choice does not necessarily create reward confounding. The dashboard's confounding preset may map one displayed control into fixed documented values of both parameters.

Generate before rows with `P(X=1)=p_heavy_before`, the logger `e1(X,U)`, and reward probability `q_0`. Generate the independent after rows with `P(X=1)=p_heavy_after`, the fixed target policy, and `q_1`. The primary OPE evaluation uses before rows and their before-population estimand. After rewards are descriptive comparison/evaluator data, not training labels for that analysis. Apply the naive-eligibility rule above whenever the logger changes.

Compute exact population truth by summing over `x`, `u`, and `a` using the configured population and frozen policy. Preserve the oracle in a separate object/file unavailable to learners. Use explicit independent RNG streams for context, hidden state, action, reward, folds, and bootstrap.

Required stress runs include good/poor overlap, model misspecification with valid logged probabilities, drift/population shift, rare rewards, hidden confounding with nominal probabilities, and an oracle-propensity diagnostic. Multi-action synthetic experiments are optional; they do not expand the binary sensitivity module's claim.

## 7. Bootstrap uncertainty

Implement two clearly labeled modes:

- `fixed_nuisance`: freeze the out-of-fold predictions, policies, folds, and chosen hyperparameters; resample observations or valid clusters and recompute each statistic. This is an approximate **fixed-nuisance bootstrap**. It does not propagate uncertainty from retraining the reward/propensity model or constructing the target policy.
- `refit_pipeline`: resample at the correct unit, refit preprocessing and nuisance models, and recompute OPE. This is an optional expensive mode. Duplicates of one original observation/cluster must not be split between nuisance-training and held-out folds.

Use 95% percentile intervals initially. Default `B=500`; full runs can use `B=2000`. A smaller smoke configuration is for runtime checks, not coverage claims. Record the quantile convention, RNG seed, resampling unit, valid replicate count, and any degenerate replicates. For SNIPW, zero-denominator replicates are invalid; report their number and abstain when the configured failure threshold is crossed.

Pair the resampling indices across target and reference policies and across compared estimators. For independent A/B arms, resample within each arm, preserving the specified time/position design, then recompute the arm difference. Do not manufacture paired observations between different arms.

IID bootstrap requires an IID approximation. With dependence, use a justified cluster/block scheme when identifiers and sufficient blocks exist. A seven-day sample with very few temporal blocks cannot establish an accurate nominal coverage claim. Record real-data bootstrap assumptions explicitly. Repeated subsampling from one fixed OBD extract is a robustness exercise, not independent population-level coverage certification.

### Coverage study

For each complete synthetic replication, generate a fresh dataset, refit nuisance models, construct its interval, and compare it with that scenario's exact population value/uplift. Use at least 100 seeds for the full study. Report empirical coverage, average width, bias, RMSE, invalid-run fraction, and Monte Carlo uncertainty in coverage. At 95% coverage and 100 independent replications, the approximate Monte Carlo standard error is `sqrt(.95*.05/100)`, about 2.18 percentage points.

The abstract's “within five percentage points of 95%” is a reporting target to assess, not a test to fake or a guarantee. Do not drop unfavorable seeds. Relative error is undefined at zero truth and unstable near zero; use absolute error and RMSE as primary metrics, and mark near-zero relative errors unavailable rather than dividing by a hidden epsilon.

## 8. High-confidence lower bound

Implement a separate bound for nonnegative IPW rewards. It is not a bootstrap interval for DR. For independent observations, fixed target policy, correct propensities, support, and `R in [0,1]`, let `X_i=w_i R_i`, choose a **prespecified** positive cap `c`, set `Y_i=min(X_i,c)`, and use sample variance `s_Y^2` with divisor `n-1`. For `n>=2`,

\[
LCB=\max\left\{0,\bar Y-
\sqrt{\frac{2s_Y^2\log(2/\delta)}{n}}-
\frac{7c\log(2/\delta)}{3(n-1)}\right\}.
\]

This constant-threshold empirical-Bernstein construction lower-bounds `E[Y]`, which is at most the untruncated target value. It is the constant-cap specialization of the truncation approach in Thomas et al.; truncation is explicit in this named bound, not a silent alteration of IPW estimates. [R4]

To choose `c` from data, use a disjoint pilot split, or a finite prespecified grid with a documented simultaneous correction. Maximizing bounds over caps on the same data without correction invalidates the advertised confidence.

For a high-confidence **uplift** bound, a target lower bound minus a baseline point estimate is insufficient. One conservative option is `LCB_target(R,delta/2) - [1-LCB_reference(1-R,delta/2)]`, by a union bound. It may be very conservative. Label it separately from the paired DR interval.

Disable the formal guarantee when provided propensities are known to omit confounders, or when temporal/adaptive dependence violates the chosen theorem's conditions. The simulator's valid IID case is the initial verified use case; an OBD bound is assumption-dependent unless a valid dependence-aware method is implemented. Never apply the formula to DR residual scores, which can be negative, without a separate derivation.

## 9. Binary hidden-confounder sensitivity

### 9.1 Scope and estimand

Implement the Kallus-Zhou style **binary, empirical box-MSM** analysis first. The original cited 2018 formulation is binary. Do not attach this binary algorithm to OBD's multi-action slate problem and call it validated. Return `not_supported` for other action spaces until a separate specification exists. [R5]

The analysis uses a globally normalized inverse-propensity estimator, not DR and not ordinary target-normalized SNIPW. It bounds uncertainty in the provided nominal probabilities under a stated odds restriction. Its empirical uncertainty envelope is not by itself a sampling confidence interval, a sharp population identified set, or a guarantee against all possible confounding.

Write `e_bar(x)=P(A=1|X=x)`, `e_true(x,u)=P(A=1|X=x,U=u)`. The assumed odds restriction is

\[
\frac1\Lambda\leq
\frac{e_{true}(x,u)/(1-e_{true}(x,u))}
{\bar e(x)/(1-\bar e(x))}
\leq\Lambda,\qquad \Lambda\geq1.
\]

For the **observed-action** nominal probability `p_i`, this yields bounds on its unknown inverse probability `W_i`:

\[
\ell_i=1+\frac{p_i^{-1}-1}{\Lambda},\qquad
u_i=1+\Lambda(p_i^{-1}-1),\qquad W_i\in[\ell_i,u_i].
\]

The box is an outer uncertainty model; do not assume arbitrary corners correspond to one coherent, calibrated latent population distribution.

### 9.2 One shared-weight objective

For policy **value**, set `c_i=2*pi_e(A_i|X_i)*R_i`. For policy **uplift**, set

\[
c_i=2[\pi_e(1\mid X_i)-\pi_{ref}(1\mid X_i)](2A_i-1)R_i.
\]

Then solve both extrema of

\[
H(W;c)=\frac{\sum_iW_i c_i}{\sum_iW_i},\qquad W_i\in[\ell_i,u_i].
\]

The factor of two comes from `E[1/p_true(A|X,U)]=2` in a binary problem with support. For uplift, **one shared vector `W`** enters target and reference simultaneously. Optimizing two values separately and subtracting their endpoints gives a different, generally looser envelope; do not present it as this same optimization.

At `Lambda=1`, `ell=u=1/p` and the lower and upper endpoints equal this specific normalized estimator. They do not generally equal DR or ordinary SNIPW. The value version can lie outside `[0,1]` in finite samples because its normalization differs from target SNIPW. Retain the raw output and its estimator name.

### 9.3 Implementable sort and scan

To maximize `H`, sort the rows by `c` ascending. For each split `k=0,...,n`, assign the lower bound to the first `k` rows and the upper bound to the remaining rows. Compute

\[
Q_k=\frac{\sum_{j<k}\ell_{(j)}c_{(j)}+
\sum_{j\geq k}u_{(j)}c_{(j)}}
{\sum_{j<k}\ell_{(j)}+\sum_{j\geq k}u_{(j)}}.
\]

The upper endpoint is `max(Q_k)`; the lower endpoint is `-upper(-c,ell,u)`. Include both all-upper and all-lower boundary splits. Prefix/suffix sums make the scan linear after sorting. Use stable ordering and `float64`; tolerate ties without adding random jitter. The endpoint choice follows because increasing a weight improves the ratio exactly when that row's `c_i` exceeds the current ratio. [R5]

### 9.4 Calibrate the injected sensitivity level

In the simulator above compute, over **all** positive-probability `(x,u)` states,

\[
\Lambda_{true}=\exp\left(\max_{x,u}\left|
\operatorname{logit}(e_1(x,u))-
\operatorname{logit}(\bar e_1(x))\right|\right).
\]

Do not call `exp(h)` the injected Lambda: marginalizing the latent variable changes the nominal logit. Do not estimate the maximum only over sampled states. A simple special-case test uses `e_bar=.5`, fair `U`, and `e_true=sigmoid(log(Lambda)*(2U-1))`, where the exact level is Lambda.

At the calibrated level, true observed inverse propensities must lie inside their intervals. The empirical oracle-weight `H(W_true;c)` must lie inside the computed extrema to numerical tolerance. This is a deterministic optimizer test. Exact **population** truth need not be inside the empirical envelope on every finite sample; assess that separately across fresh simulations and report sampling variability.

### 9.5 Tipping point

For an improvement claim, define `Lambda_star=inf{Lambda>=1: lower_uplift(Lambda)<=0}`. On a grid report the first crossing **and its preceding bracket**, not a fabricated exact threshold. Optional bisection can refine the bracket using a named numerical tolerance.

- Already nonpositive at Lambda 1: `Lambda_star=1`, nominal improvement not established by this estimator.
- No crossing up to `Lambda_max`: report `>Lambda_max`; do not report infinity.
- Negative direction: define the analogous harm threshold from the upper envelope and label the direction.
- A robustness curve without a sampling adjustment must never be called a 95% confidence band.

## 10. Meaningful tests and acceptance evidence

These checks protect substantive mathematical behavior; avoid tests that merely duplicate implementation lines.

1. Hand-computed tiny arrays verify all estimator formulas and paired uplift. Policy equality gives zero uplift; uniform reward zero gives zero values where defined.
2. Switch-DR limits give DM and DR. Equal importance weights give `ESS=n`; one nonzero weight gives `ESS=1`.
3. Invalid distributions, zero propensities, action misalignment, missing support, and SNIPW zero denominators produce the stated structured failure behavior.
4. A fold sentinel verifies that an evaluation row/cluster and its duplicates never supply reward labels to its prediction model.
5. The exact Simpson table yields all values above and the decomposition closes to floating-point tolerance.
6. Sensitivity at Lambda 1 collapses to its named nominal normalized estimator. Lower bounds cannot increase and upper bounds cannot decrease as Lambda increases.
7. For `n<=12`, enumerate all `2^n` choices `W_i in {ell_i,u_i}` and compare both extrema with sort-and-scan. This independently verifies the optimizer. Include equal outcomes, mixed positive/negative uplift contributions, ties, constant outcomes, and highly unequal nominal probabilities.
8. Verify oracle inverse-propensity containment using the **enumerated** injected Lambda, and containment of the empirical oracle-weight objective.
9. A confidence-bound test checks the constant-cap formula against hand arithmetic, validates assumptions, and rejects `n<2` or invalid caps. A simulation assesses failure frequency; one favorable seed is not proof.
10. Run the full coverage/accuracy study with a fixed published seed list, retain every run, and report actual outcomes even when they miss goals.

## Primary references

Sources checked on 2026-12-12. Code should preserve these links in its method documentation and record library versions separately.

- **R1.** Dudik, Langford, Li (2011), *Doubly Robust Policy Evaluation and Learning*: <https://arxiv.org/abs/1103.4601>.
- **R2.** Open Bandit Pipeline estimator API, including the explicit Switch-DR formula and position-aware action probabilities: <https://zr-obp.readthedocs.io/en/latest/_autosummary/obp.ope.estimators.html>.
- **R3.** Wang, Agarwal, Dudik (2017), *Optimal and Adaptive Off-policy Evaluation in Contextual Bandits*: <https://proceedings.mlr.press/v70/wang17a.html> and <https://proceedings.mlr.press/v70/wang17a/wang17a.pdf>.
- **R4.** Thomas, Theocharous, Ghavamzadeh (2015), *High Confidence Off-Policy Evaluation*, especially Theorem 1: <https://psthomas.com/papers/Thomas2015.pdf>.
- **R5.** Kallus and Zhou (2018), *Confounding-Robust Policy Improvement*, binary setup, normalization, and Theorem 2: <https://papers.nips.cc/paper_files/paper/2018/file/3a09a524440d44d7f19870070a5ad42f-Paper.pdf>.

The Simpson arithmetic, implementation boundaries, conservative uplift-bound construction, simulator parameterization, and acceptance cases above are project design decisions and direct algebra, not claimed quotations or new published theorems.

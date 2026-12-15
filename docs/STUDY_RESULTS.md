## Would you roll out this policy?

**Saved study results · Team Sky · Theme 2, Problem 3**

These figures come from fixed experiments. Changing the live simulator has no effect here. Differences in click rates are in percentage points (pp).

### 1 · A gain on the dashboard, a loss for the original audience

In the synthetic Simpson run (seed 2026, 20,000 decisions per period), the observed click rate rose **2.97 pp**. Heavy users grew from 20% to 80% of the audience. For the original mix, increasing the probability of action 1 from 20% to 80% gave a doubly robust (DR) estimate of **−0.914 pp**. The paired 95% bootstrap interval was **−1.266 to −0.559 pp**, conditional on the fitted predictions.

The simulator alone knows the exact breakdown. The policy cost 0.72 pp, the audience change added 4.32 pp and drift contributed zero. That gives an expected raw gain of 3.60 pp. Sampling explains the difference from 2.97 pp.

### 2 · When should we withhold a verdict?

| Stress test | DR intervals covering truth | Verdicts withheld or inconclusive |
|---|---:|---:|
| Audience shift | 97/100 | 0/100 |
| Weak overlap | 92/100 | 100/100 |
| Hidden confounding | 0/100 | 100/100 |

These are three of seven scenarios in the 700-run coverage study. Weak overlap left an average effective sample of about 25 for the target despite 20,000 logs. Under hidden selection, repeating the bootstrap cannot reveal missing assignment information. The binary sensitivity tool explores how far assignment odds could change before the normalized effect loses its sign. Its range excludes sampling uncertainty.

**Real data · Hold the decision.** Across three Open Bandit Dataset campaigns, 8,962,550 eligible first-position observations yielded six comparisons and zero reliable verdicts. In campaign *all*, Random → frozen BTS suggested +0.0893 pp and BTS → Random suggested −0.1428 pp. Each compares replacement with its own observed logger. The frozen policy differs from historical behavior, and reverse support is uncertain. Obtain deployed probabilities by time and verify action coverage. Opposite-arm click rates are noisy benchmarks.

### 3 · What improved in the experiment?

Our experimental C02 method reduces the influence of extreme differences in policy weights. In the original 300 weak-overlap runs, it lowered root mean squared error (RMSE) by 26.37% versus DR at the cost of greater absolute bias. Direct Method and Switch-DR had slightly lower RMSE still.

We then changed the model predicting rewards on 300 fresh simulations. Each row uses 100 paired datasets. Lower RMSE is better.

| Scenario | C02 with LightGBM (pp) | C02 with logistic regression (pp) | Change in RMSE |
|---|---:|---:|---:|
| Weak overlap · primary | 0.94692 | 1.00860 | 6.51% higher |
| Reversed rewards | 1.59788 | 0.66993 | 58.07% lower |
| Moderate overlap | 0.63014 | 0.51366 | 18.48% lower |

**Keep DR as the primary estimator.** The main test failed to show improvement. The paired 95% bootstrap interval for the RMSE difference spanned −0.144 to +0.266 pp. The two secondary gains depended on the scenario. Logistic Direct Method did better on reversed rewards and logistic DR with optimistic shrinkage did better at moderate overlap. These simulations establish no real-world gain.

For replication see README.md, docs/FINAL_REPORT.md, docs/FULL_OBD.md and docs/NOVELTY_AND_ABLATIONS.md.

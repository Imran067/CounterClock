# Full Open Bandit Dataset study · F01

The [publisher archive](https://research.zozo.com/data_release/open_bandit_dataset.zip) identifies itself as Open Bandit Dataset 1.0. Credit goes to ZOZO and Saito et al. under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We counted 26,892,285 records across six files, excluding headers. [Table 1 of the paper](https://arxiv.org/pdf/2008.07146) totals 26,703,169. The archive has 12,357,200 BTS rows in campaign `all` versus 12,168,084 in the table. The reason for this difference is unknown. We retained the archive rows under the same eligibility rules in every campaign.

Archive SHA-256 is `e8ec18196582a5937381a1776382ca940689b90a18d2dcd1fb635be6df614d78`. The local file `data/raw/obd_full/source.json` records individual hashes. Original sample outputs remain in `artifacts/obd`.

## Comparison design

Each campaign has its own item universe and common UTC time window during November 24–30, 2019. The unit is an immediate click per first-slot recommendation. The analysis validates every position, retains position 1 (index 0) and uses every eligible row in the intersection. The CSV record offset, arm and source digest identify each row. No outcome filtering or pooling across campaigns was applied.

The estimator uses three day-group folds with LightGBM, a fixed target policy and the observed source click rate as the reference. Predictions are reused only for identical inputs within the same held-out fold. Each fit still uses every training row. Paired percentile intervals use 500 draws of six-hour blocks, conditional on predictions and policy tables. With 28 blocks per arm and no user identifiers, dependence remains a limitation. Observed opposite-arm means have sampling error. Their absolute difference from DR measures agreement, not error against known truth.

## Findings

All six full-release comparisons completed. The 8,962,550 eligible source rows had 50,311 clicks. In campaign `all`, both point estimates changed sign relative to the small sample. Both paired intervals became narrower and both estimated target rates came closer to the observed opposite arm. This comparison uses each release’s own overlap window. It cannot isolate sample size as the sole cause.

R denotes Random. BTS denotes Bernoulli Thompson sampling. The target when scoring Random logs is a frozen approximation. Each interval concerns the paired target minus observed source effect in percentage points (pp). Gap is the absolute difference between estimated target and observed opposite rates.

| Data | Direction | Rows | Clicks | ESS | Gap (pp) | DR effect [95% interval] (pp) |
|---|---|---:|---:|---:|---:|---:|
| sample | R → BTS | 3,321 | 13 | 642 | 0.1656 | -0.2297 [-0.3711, -0.0855] |
| sample | BTS → R | 3,360 | 11 | 85 | 0.0207 | +0.0848 [-0.2485, +0.5860] |
| all | R → BTS | 458,004 | 1,622 | 83,725 | 0.0508 | +0.0893 [+0.0400, +0.1385] |
| all | BTS → R | 4,118,478 | 20,357 | 95,842 | 0.0026 | -0.1428 [-0.1749, -0.1089] |
| men | R → BTS | 150,936 | 812 | 35,400 | 0.1410 | +0.0455 [-0.0384, +0.1461] |
| men | BTS → R | 1,358,869 | 9,845 | 6,808 | 0.0159 | -0.1706 [-0.2225, -0.1176] |
| women | R → BTS | 288,137 | 1,392 | 56,051 | 0.0134 | +0.1594 [+0.0961, +0.2279] |
| women | BTS → R | 2,588,126 | 16,283 | 1,834 | 0.0246 | -0.1706 [-0.2094, -0.1319] |

**No reliable verdict in any direction.** Every full-data arm cleared the 20-click floor. Frozen BTS differed from logged probabilities by up to 0.94635, 0.68627 and 0.95782 in all, men and women respectively, above the 0.005 tolerance. In reverse the support of every target action could not be verified. Effective sample size (ESS) was 2.327%, 0.501% and 0.071% of BTS rows, below 5%. A narrow conditional interval cannot fix either problem.

| Both directions together | Wall time (s) | Peak RSS (MiB) | Separate indexing (s) |
|---|---:|---:|---:|
| Sample | 4.43 | 272 | — |
| Full all | 104.68 | 3,077 | 32.97 |
| Full men | 31.47 | 1,215 | 9.61 |
| Full women | 61.59 | 2,087 | 18.00 |

These single-machine measurements exclude download, extraction and policy export. The indexed and sample readers perform different preparation work.

## Reproduce on Ubuntu

Start from the project root in a fresh checkout. Follow the README for the native environment, sample files and isolated OBP 0.5.7 installation. Use the existing sample policy export if available. Skip completed preparation steps on an existing machine. Choose fresh output paths for additional experiments. The comparison script reads the paths below.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p data/raw/obd_full artifacts/full-study
curl -fLsS --retry 2 -C - https://research.zozo.com/data_release/open_bandit_dataset.zip -o data/raw/obd_full/zozo.zip
/usr/bin/time -v .venv/bin/python scripts/prepare_full_obd.py > artifacts/full-study/extraction.log 2>&1
for name in men women all; do
  conf=data/processed/full_$name.json
  if [ ! -e "data/processed/bts_${name}_policy.npz" ]; then
    .venv-obp/bin/python scripts/export_bts_policy.py --config "$conf"
  fi
  /usr/bin/time -v .venv/bin/python scripts/index_full_obd.py "$name" > artifacts/full-study/$name-index.log 2>&1
done
for name in sample men women all; do
  conf=data/processed/full_$name.json
  if [ "$name" = sample ]; then conf=configs/obd.yaml; fi
  /usr/bin/time -v .venv/bin/countercheck obd --config "$conf" --output artifacts/full-study/$name > artifacts/full-study/$name-run.log 2>&1
done
.venv/bin/python scripts/compare_full_obd.py
```

Open **Real-data evaluation** in Streamlit and select the campaign and direction. The sample stays the default. The `artifacts/full-study` folder contains a comparison PDF, comparison.csv, resources.csv, process logs and per-direction run.json, audit.json, score tables and verdict cards. Each index stores source and partition hashes. The evaluator rechecks these before reading any indexed results. Data and generated artifacts stay local.

## How well does the previous minute predict BTS?

The diagnostic uses only the immediately preceding UTC minute. Across the three F01 BTS cohorts there are 8,065,473 first-position decisions over 10,080 observed minutes per campaign. The source is observed.parquet under each bts_to_random result. The scripts verify hashes and read only time, position, action and logged factual probability columns for prediction and scoring. No reward column enters the forecasts. The first minute and any gaps fall back to the frozen prior.

1. **Count forecast** adds ten frozen-prior pseudocounts to the preceding minute's item counts and normalizes.
2. **Probability completion** averages previously logged propensities for each item seen in that minute. It divides residual mass among unseen items proportional to the frozen prior. If the observed means exhaust the mass or every item appeared, it normalizes the observed vector. This additional exploratory check followed inspection of count errors.

Each row scores only the probability of the action actually logged in the current minute. MAE and maximum errors use probability units. The last two columns count errors above 0.005 as fractions of rows and minutes with at least one predicted zero, respectively. Triples run from frozen to counts to completion.

| Campaign | Rows | MAE | Maximum absolute error | Above tolerance | Completion minutes with zeros |
|---|---:|---|---|---|---:|
| all | 4,118,478 | .13549 / .04174 / .01973 | .94635 / .95412 / .95392 | 86.93% / 87.15% / 45.51% | 2,084 |
| men | 1,358,869 | .11813 / .05975 / .01134 | .68627 / .69395 / .68448 | 93.43% / 92.06% / 40.31% | 355 |
| women | 2,588,126 | .16844 / .04804 / .01753 | .95782 / .96270 / .96280 | 92.42% / 90.20% / 43.95% | 1,376 |

Completion reduced MAE versus frozen by 85.44%, 90.40% and 89.59%. The maximum error increased in two campaigns. Rare actions are underrepresented by factual scoring. The public rows provide one chosen probability per decision and leave the other probabilities undetermined. Earlier rows cannot establish the current policy state. Exact reconstruction requires time-aligned deployed distributions or equivalent states and update rules. No fitted forecast enters OPE denominators, frozen targets, support checks or decisions. These exploratory comparisons reuse examined data and provide no evidence of improved reward estimation.

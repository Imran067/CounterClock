# CounterCheck

**Did the new recommendation rule work, or did the audience change?**

Team Sky · Perceptron 2026 · Theme 2, Problem 3

[**Open the judges’ presentation (PDF)**](docs/presentation/CounterCheck-Finals.pdf) · [Presenter guide](docs/presentation/CounterCheck-Presenter-Guide.pdf) · [One-page rehearsal sheet](docs/presentation/CounterCheck-Rehearsal-Sheet.pdf) · [Results](docs/STUDY_RESULTS.md)

CounterCheck is a local Python and Streamlit application for off-policy evaluation. It estimates how an alternative policy would perform on the original population using logged decisions, rewards and selection probabilities. It reports uncertainty and withholds a verdict when the data cannot support one.

In the default synthetic demo, click rates rise from **3.67% to 6.64%**. Heavy users grew from 20% to 80% of the audience. Holding the original audience fixed, the estimated policy effect is **−0.914 percentage points** with a paired 95% bootstrap interval of −1.266 to −0.559. The exact simulator effect is −0.72 points. Only the evaluator sees that truth.

## Present the project

Use slides 1–9 for the talk and 10–13 for questions. The PDFs are self-contained. The [editable slide source](docs/presentation/CounterCheck-Finals.html) can be reprinted with `.venv/bin/python scripts/render_finals.py` on a prepared Ubuntu machine with Chrome or Chromium and Noto Sans fonts.

| Read or present | What it covers |
|---|---|
| [Finals deck](docs/presentation/CounterCheck-Finals.pdf) | The decision, live demo, evidence, research and next steps |
| [Presenter guide](docs/presentation/CounterCheck-Presenter-Guide.pdf) | Worked examples, charts, setup, speaking notes and judge questions |
| [Rehearsal sheet](docs/presentation/CounterCheck-Rehearsal-Sheet.pdf) | Four-minute walkthrough and fallback |
| [Hidden bias explained](docs/presentation/CounterCheck-Hidden-Bias-Explained.pdf) | Sampling uncertainty, odds sensitivity and the cost of wider regions |
| [Open Bandit Dataset explained](docs/presentation/CounterCheck-Full-OBD-Explained.pdf) | Sample versus full cohorts, six comparisons and historical policy forecasts |
| [C02 explained](docs/presentation/CounterCheck-C02-Explained.pdf) | Signed weight shrinkage, nine estimators and the reward-model comparison |

## What changed in December 2026

- **Dashboard.** The new Study results page includes a downloadable summary. It works from a fresh clone without the raw dataset. Live synthetic runs and saved reports remain separate.
- **Real data.** The [full-release study](docs/FULL_OBD.md) processed 26,892,285 archive rows and used 8,962,550 first-slot decisions. Both directions across three campaigns withheld verdicts. Two historical forecasts tested whether preceding-minute behavior explains the mismatch. The second reduced average factual probability error by 85–90% across campaigns. Exact historical distributions remain unknown.
- **Estimator research.** In [900 simulations](docs/NOVELTY_AND_ABLATIONS.md), signed shrinkage reduced root mean squared error by 26.37% versus DR on the 300 weak-overlap runs. Bias increased and two simpler methods did slightly better. In a further 300 paired comparisons, switching reward models increased primary error by 6.51%. DR remains the primary estimator.
- **Hidden bias.** The [700-run benchmark](docs/FINAL_REPORT.md) found that ordinary intervals missed all 100 confounded effects. A separate 200-run calibration study tested a conservative region. At an odds factor of 16 it covered all 100 confounded effects, averaged 49.69 percentage points wide and resolved no directions.
- **Testing and offline use.** The [scoped rehearsal](OFFLINE_READINESS.md) checked live and cached runs, saved full-release results, the new summary and standalone HTML. Device-wide disconnection remains unverified.

## How it works

The simulator separates logged feedback from evaluation truth. The real-data adapter aligns item IDs, time windows and recommendation position. Reward predictions are out of fold. Direct Method, inverse propensity weighting, self-normalized weighting, doubly robust estimation and Switch-DR use the same logged data. Paired resampling preserves the comparison. The app checks support, effective sample size, reward counts and policy mismatch before summarizing evidence.

The binary synthetic sensitivity envelope addresses hidden selection separately from sampling uncertainty. Real-data arm averages are observed benchmarks with sampling error. See [methods and sources](docs/10_SOURCES_AND_VERIFICATION.md) and the [requirements review](docs/JUDGING.md).

## Run on Ubuntu

From the repository root with Git and uv installed, run

```bash
uv sync --locked --python 3.12 --extra dev --extra lightgbm
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pytest -q
ruff check .
countercheck run --config configs/simpson.yaml --output artifacts/new-demo
scripts/run_demo.sh
```

Open http://127.0.0.1:8501. Select **Synthetic lab → Population shift · Simpson → Run analysis**. Inspect **Evidence checks** and **Sensitivity**, then open **Study results** from the sidebar. Stop with Ctrl+C. With the prepared environment skip synchronization. Use a fresh output path on repeat runs. Open `artifacts/new-demo/verdict.html` for the standalone report.

## Reproduce experiments

Run the following commands with the environment active. The OBD command requires the optional setup below.

```bash
countercheck simulate --config configs/smoke.yaml --output artifacts/new-logs
countercheck evaluate --input artifacts/new-logs --config configs/smoke.yaml --output artifacts/new-logs/evaluation
countercheck report --input artifacts/new-logs/evaluation
countercheck benchmark --config configs/coverage.yaml --output artifacts/replication
countercheck obd --config configs/obd.yaml --output artifacts/obd-replication
```

Repeat the identical benchmark command to resume matching attempts. Use --overwrite only to deliberately replace results.

## Optional real-data setup

The OBD viewer defaults to `artifacts/obd`. The saved dataset selector also detects `artifacts/full-study/{all,men,women}`. To prepare missing inputs on Linux x86-64 only, use these one-time steps while online, skipping existing files and environments.

```bash
.venv/bin/python compat/fetch_sample.py
uv venv --python 3.10 .venv-obp
uv pip install --python .venv-obp/bin/python -r compat/obp-linux-py310.txt
.venv-obp/bin/python compat/parity.py
.venv-obp/bin/python scripts/export_bts_policy.py
.venv/bin/countercheck obd --config configs/obd.yaml --output artifacts/obd
```

See [offline readiness](OFFLINE_READINESS.md), [demo runbook](docs/08_DEMO_RUNBOOK.md) and [project status](PROJECT_STATUS.md). Raw OBD data, private submission PDFs and generated run folders stay local. The saved real-data viewer needs prepared outputs.

## Compare nine estimators

The [C02 study](docs/NOVELTY_AND_ABLATIONS.md) tests shrinking a signed policy difference under poor overlap. DR remains the application default. The pilot and 900-run synthetic study work independently of real data. Only the last two commands require all six [full-release runs](docs/FULL_OBD.md).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python scripts/contrast_study.py pilot
.venv/bin/python scripts/contrast_study.py final
.venv/bin/python scripts/contrast_study.py obd
.venv/bin/python scripts/contrast_report.py
```

Matching synthetic reruns resume saved attempts. Results are in `artifacts/c02/final/summary.json`, `artifacts/c02/metrics.csv`, `artifacts/c02/obd/comparison.csv` and `artifacts/c02/CounterCheck-C02.pdf`.

## Reproduce the paired reward-model comparison

With the locked environment including LightGBM, run the following from the project root.

```bash
.venv/bin/python scripts/c02_models.py pilot
.venv/bin/python scripts/c02_models.py final
```

Inspect `artifacts/c02/models/final/summary.json` and the [registered analysis](docs/NOVELTY_AND_ABLATIONS.md). The script resumes matching saved attempts and refuses changed specifications.

## Stress-test hidden bias and historical policy mismatch

After the locked setup, the first two commands run the binary synthetic study. The last two require the [full F01 artifacts](docs/FULL_OBD.md) and original policy exports, in order.

```bash
.venv/bin/python scripts/confounding_check.py pilot
.venv/bin/python scripts/confounding_check.py final
.venv/bin/python scripts/bts_history.py
.venv/bin/python scripts/bts_completion.py
```

Read `artifacts/c01/confounding/final/summary.json` and the per-campaign JSON under `artifacts/full-study/completion`. Synthetic runs resume matching specifications. Historical scripts require fresh history and completion directories. Preserve earlier results when repeating the analysis.

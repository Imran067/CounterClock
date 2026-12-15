# CounterCheck

CounterCheck estimates how a proposed policy would perform on the same population as a logged policy. Explore a before/after reversal, compare estimators, and see when sparse rewards or poor overlap make a verdict unreliable.

The [evaluation report](docs/FINAL_REPORT.md) covers 700 synthetic runs and both directions of the Open Bandit Dataset sample. The [full-release study](docs/FULL_OBD.md) adds all three campaigns and six comparisons. Private source PDFs and generated run directories stay local. You can run the synthetic demo and tests from a fresh clone.

For the competition, see the [judging review](docs/JUDGING.md). Choose **Study results** in the sidebar to read or download the [fixed evidence summary](docs/STUDY_RESULTS.md) without loading raw data.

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

Open http://127.0.0.1:8501 and choose Run analysis. Stop with Ctrl+C. With the prepared environment skip synchronization. Use a fresh output path on repeat runs. Open `artifacts/new-demo/verdict.html` for the standalone report.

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

See [offline readiness](OFFLINE_READINESS.md), [demo runbook](docs/08_DEMO_RUNBOOK.md) and [project status](PROJECT_STATUS.md). The two real-data analyses both withheld a verdict.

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

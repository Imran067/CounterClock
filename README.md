# CounterCheck

Run from /home/imran/Documents/CounterClock on Ubuntu. The [evidence report](docs/FINAL_REPORT.md) covers measured results and limitations. The original kit notes are retained below as historical context.

```bash
uv sync --locked --python 3.12 --extra dev --extra lightgbm
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pytest -q
ruff check .
countercheck run --config configs/simpson.yaml --output artifacts/new-demo
scripts/run_demo.sh
```

Open http://127.0.0.1:8501 and choose Run analysis. Stop with Ctrl+C. With the prepared environment skip synchronization. Use a fresh output path on repeat runs. The existing saved card is [here](artifacts/simpson/verdict.html). For separate steps and studies use

```bash
countercheck simulate --config configs/smoke.yaml --output artifacts/new-logs
countercheck evaluate --input artifacts/new-logs --config configs/smoke.yaml --output artifacts/new-logs/evaluation
countercheck report --input artifacts/new-logs/evaluation
countercheck benchmark --config configs/coverage.yaml --output artifacts/replication
countercheck obd --config configs/obd.yaml --output artifacts/obd-replication
```

Repeat the identical benchmark command to resume matching attempts. Use --overwrite only to deliberately replace results. The OBD viewer reads artifacts/obd. To prepare missing inputs on Linux x86-64 only, use these one-time steps while online, skipping existing files and environments.

```bash
.venv/bin/python compat/fetch_sample.py
uv venv --python 3.10 .venv-obp
uv pip install --python .venv-obp/bin/python -r compat/obp-linux-py310.txt
.venv-obp/bin/python compat/parity.py
.venv-obp/bin/python scripts/export_bts_policy.py
.venv/bin/countercheck obd --config configs/obd.yaml --output artifacts/obd
```

See [offline readiness](OFFLINE_READINESS.md), [demo runbook](docs/08_DEMO_RUNBOOK.md) and [project status](PROJECT_STATUS.md). The two real-data analyses both withheld a verdict.

# CounterCheck

Run from the repository root on Ubuntu. The [evidence report](docs/FINAL_REPORT.md) covers measured results and limitations. The original kit notes are retained below as historical context. Links to private source PDFs and generated evidence refer to the prepared local workspace. A fresh clone can run the app and tests without those files. The original kit integrity check requires the locally supplied documents.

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

---

<details><summary>Archived starter kit, superseded by the instructions above</summary>

# CounterCheck: final local Codex build kit

**Project context:** CounterClock_Techfest. **Application:** CounterCheck, the Team Sky proposal for Perceptron 2026, Theme 2, Problem 3.

This folder is a complete specification and starter scaffold for asking Codex to build the application on your computer. It includes the original briefs, persistent instructions, a master prompt, phase prompts, statistical contracts, example configurations, schemas, hand-calculated fixtures, and setup checks. **It is not a finished CounterCheck application.** Application commands below become available as Codex implements the stages. The kit verification scripts run now with standard Python.

## Start with the final guide

Follow [START_HERE.md](START_HERE.md) for the exact installation, integrity-check, launch, resume, and offline-rehearsal steps. This final revision explicitly requires local Git milestone commits, detailed attempt/experiment journals, a bounded novelty investigation, and evidence-based offline readiness.

## Quick start

1. Extract the whole final ZIP into a fresh folder for a new build. Open the `countercheck-codex-kit` folder in your terminal or editor. Keep its files together.
2. Prepare Git, uv, and Codex using [START_HERE.md](START_HERE.md), then run `uv python install 3.12`. A separate Python installer is not needed for this route.
3. Run `uv run --no-project --python 3.12 python scripts/doctor.py` and `uv run --no-project --python 3.12 python scripts/validate_kit.py --verify-release`. These inspect the kit before application setup. Optional YAML/JSON Schema checks may be skipped until development dependencies are installed.
4. Start Codex **in this folder** with `codex --sandbox workspace-write --ask-for-approval on-request --search`, complete normal sign-in if requested, and paste the launch instruction below. If using the IDE extension, open this folder as your workspace and send the same instruction.
5. Let Codex build through the stages, run its checks, and update `PROJECT_STATUS.md`. Use `prompts/RESUME.md` in a later session. Git commits remain subject to the actual local permissions and author configuration; record blockers instead of claiming a commit succeeded.

### Paste this into Codex

```text
Build CounterCheck in this repository by following AGENTS.md and MASTER_PROMPT.md.
Read START_HERE.md, PROJECT_STATUS.md, PLANS.md, DECISIONS.md,
IMPLEMENTATION_LOG.md, EXPERIMENT_LOG.md, and docs/01_REQUIREMENTS.md first.
Then read the statistical, architecture, data, OBD, testing, and UI specifications
when their stages require them. Execute the implementation; do not stop at a plan.
Start with a runnable synthetic end-to-end slice, then finish all nine stages,
including local Git checkpoints, detailed journals, novelty work, and offline readiness.
Use the included fixtures and preserve honest labels for unavailable real data,
empirical benchmarks, approximate intervals, and unsupported sensitivity analysis.
Make routine implementation decisions yourself, record important changes, and
verify each completed stage. Finish with exact local run commands and actual
results, clearly identifying anything blocked or unfinished.
```

You can also start the interactive CLI with a short prompt:

```bash
codex --sandbox workspace-write --ask-for-approval on-request --search "Read AGENTS.md and MASTER_PROMPT.md and implement CounterCheck through the staged plan."
```

Codex recognizes `AGENTS.md` as project guidance. Other filenames in this kit are project conventions, so the prompt explicitly tells Codex to read them. There is no custom Codex configuration that changes your permissions or selects a model. [Official guidance](https://developers.openai.com/codex/guides/agents-md).

## What Codex will build

| Component | Intended behavior |
| --- | --- |
| Simulator | Generates logged bandit feedback, hidden evaluator-only counterfactuals, and controlled overlap, composition shift, temporal drift, model error, and hidden confounding. |
| Estimators | DM, IPW, SNIPW, DR, Switch-DR, and a carefully scoped replay baseline. |
| Reward models | Cross-fitted probability models; a simple fallback and optional LightGBM. |
| Trust checks | Overlap diagnostics, clearly labeled bootstrap intervals, a valid bounded-IPW lower confidence bound when its assumptions hold, and binary synthetic confounding sensitivity. |
| OBD evaluation | Random-to-BTS and BTS-to-Random comparisons using explicit campaign, time, action mapping, and position handling. |
| Reports | JSON, CSV, figures, and an HTML verdict card with provenance and limitations. |
| Local dashboard | Streamlit controls for synthetic experiments and a viewer for completed real-data runs. |

The full design follows the abstract, with recorded corrections where the proposal leaves statistical or engineering details ambiguous. See [DECISIONS.md](DECISIONS.md).

## Defaults chosen for you

- Python 3.12 for the main application; CPU execution; no GPU requirement.
- A native implementation of the small OPE formulas, with tests and optional OBP parity checks.
- An isolated Python 3.10 environment for the legacy `obp==0.5.7` adapter if it can be resolved locally. This avoids making the main demo depend on legacy dependencies.
- NumPy, pandas, SciPy, scikit-learn, optional LightGBM, Matplotlib, Streamlit, Typer, PyYAML, and Pydantic. The initial version ranges are a **resolver input**, not a tested lock. Codex must produce and verify the actual lock in Stage 1.
- Synthetic data first; no paid API or hosted database needed by the application. Codex itself still needs its normal access and sign-in.
- Small local runs by default; full real data and long evaluation sweeps are explicit configurations.
- A fixed DR primary analysis. Diagnostics may suppress a verdict; they must not select the estimator closest to known test truth.

## Files you should know

| File or folder | Purpose |
| --- | --- |
| [START_HERE.md](START_HERE.md) | Exact ordered setup, launch, resume, and offline-demo steps. |
| [AGENTS.md](AGENTS.md) | Durable working rules, scope, completion definition, and scientific safeguards. |
| [MASTER_PROMPT.md](MASTER_PROMPT.md) | The complete implementation assignment. |
| [PLANS.md](PLANS.md) | Ordered milestones and acceptance gates. |
| [PROJECT_STATUS.md](PROJECT_STATUS.md) | Session handoff; initially records that implementation has not started. |
| [DECISIONS.md](DECISIONS.md) | Explicit design choices and changes from the abstract. |
| [IMPLEMENTATION_LOG.md](IMPLEMENTATION_LOG.md) | Append-only history of attempted implementations, failures, and decisions. |
| [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md) | Planned scientific comparisons and actual outcomes. |
| [docs/NOVELTY_AND_ABLATIONS.md](docs/NOVELTY_AND_ABLATIONS.md) | Prior-work review, bounded candidates, and novelty/ablation evidence. |
| [OFFLINE_READINESS.md](OFFLINE_READINESS.md) | Verified network conditions and offline demonstration status. |
| [docs/01_REQUIREMENTS.md](docs/01_REQUIREMENTS.md) | Official requirements and abstract promises mapped to evidence. |
| [docs/03_STATISTICAL_SPEC.md](docs/03_STATISTICAL_SPEC.md) | Estimands, estimator formulas, uncertainty, and sensitivity. |
| [docs/05_OBD_PROTOCOL.md](docs/05_OBD_PROTOCOL.md) | Real-data protocol and the limits of BTS reconstruction. |
| [docs/06_TESTING_AND_EVALUATION.md](docs/06_TESTING_AND_EVALUATION.md) | Scientific tests, benchmarking, and release acceptance. |
| [prompts/](prompts/) | Stage-specific, resume, audit, repair, and fast-track prompts. |
| [configs/](configs/) | Starting experiment settings to validate and implement. |
| [fixtures/](fixtures/) | Exact small examples; these are not benchmark results. |
| [schemas/](schemas/) | Machine-readable run-result and feedback metadata contracts. |
| [sources/](sources/) | Unchanged source PDFs, hashes, and a normalized reading guide. |

## Local environment workflow

Stage 1 should choose **one** reproducible main environment route. Recommended with an installed [uv](https://docs.astral.sh/uv/) executable:

```bash
uv sync --python 3.12 --extra dev --extra lightgbm
uv run python scripts/doctor.py
```

After resolution, commit the generated `uv.lock`. Use `uv sync --frozen --extra dev --extra lightgbm` for clean-environment verification. The first resolve may require internet access. An alternative is Python 3.12 with a virtual environment and `python -m pip install -e ".[dev,lightgbm]"`, followed by a recorded complete dependency snapshot. Do not mix lock strategies without documenting the change. LightGBM is an explicit optional extra: if its native package cannot install, resolve the core with `--extra dev` alone, use the documented model fallback, and keep the LightGBM requirement visibly unverified until resolved.

On Windows, run from PowerShell or your normal editor terminal. The kit's Python checks are platform independent. If a shell command needs adjustment, have Codex adapt it to the detected shell. Do not change global Python or install the legacy OBP dependency into your main environment.

The exact dependency solve belongs to Codex Stage 1. You can start Codex after the standard-library kit checks; you do not have to install the scientific stack manually first.

## Commands the completed application must support

These are the agreed target interface, **not executable features of the unbuilt kit**:

```bash
uv run countercheck simulate --config configs/simpson.yaml --output artifacts/simpson
uv run countercheck evaluate --input artifacts/simpson --config configs/simpson.yaml --output artifacts/simpson/evaluation
uv run countercheck report --input artifacts/simpson/evaluation
uv run countercheck benchmark --config configs/coverage.yaml --output artifacts/coverage
uv run countercheck obd --config configs/obd.yaml --output artifacts/obd
uv run streamlit run app/streamlit_app.py
uv run pytest
uv run ruff check .
```

Reports must be reproducible from saved results. The Streamlit demo must work with synthetic data even when OBD is absent. An unavailable OBD run is a visible blocked requirement, never a fabricated real-data result.

## If you have limited time

Use [prompts/FAST_TRACK.md](prompts/FAST_TRACK.md). It prioritizes a working simulator, correct OPE, the before/after reversal, diagnostics, an exported verdict, and a small dashboard. Keep a clear list of unfinished abstract commitments. A smaller verified demo is acceptable as a development checkpoint; it is not completion of the full abstract.

## What has been checked in this delivered kit

The source PDFs were read, the central methods and data assumptions were reviewed against primary references, the hand-calculated fixtures were independently recomputed, and the Markdown/config/schema structure was checked. Application code, full OBD experiments, interval coverage, and package resolution on your computer remain for Codex to implement and verify. See [KIT_VALIDATION.md](KIT_VALIDATION.md) for the recorded kit checks.

For an unchanged extracted copy, `python scripts/validate_kit.py --verify-release` also checks every bundled file against `MANIFEST.json`. After intentional edits by Codex, those release hashes will naturally differ; ordinary kit/source checks remain separate. With the development dependencies installed, add `--strict` for YAML/TOML and JSON Schema validation.

</details>

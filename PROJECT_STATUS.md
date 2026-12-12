# Project status and session handoff

## Current handoff • 12 December 2026, Asia/Kolkata

All nine implementation stages exercised locally. Official MVP verified. The two official small-sample OBD runs withheld verdicts. The full data and exact deployed BTS history were not tested. Coverage under confounding failed, and the diagnostic ablation did not support superiority. Automated scoped offline checks passed. Full-device confirmation remains open.

Run `scripts/run_demo.sh` in /home/imran/Documents/CounterClock and open http://127.0.0.1:8501. Start with [measured evidence and R01–R28](docs/FINAL_REPORT.md), [offline scope](OFFLINE_READINESS.md) and [presentation steps](docs/08_DEMO_RUNBOOK.md). The latest stage checkpoints below supersede the archived kit snapshot. See `git log --oneline -9` for the nine local commits.

## Original kit state (historical, dated checkpoints follow below)

- Application implementation: **not started**.
- Delivered: specification, Codex prompts, environment scaffold, contracts, fixture inputs, source documents, and kit validation utilities.
- Scientific/application results: **none yet**. Fixture expectations are analytically calculated examples, not experimental evidence.
- Core dependency lock: **not yet resolved on the user's machine**.
- Real OBD data: **not bundled**. The supplied PDFs are bundled; OBD itself is external.
- Last completed task: prepare the final build kit with Git checkpoints, attempt/experiment journals, novelty work, and offline-readiness instructions.
- Local application Git commits: **none created by this kit**; initialize/inspect and commit during local implementation.
- Novelty investigation: **not started**.
- Offline application readiness: **not_run**; no offline application test has been executed.
- Next task: execute Stage 1 in `PLANS.md` and `prompts/01_FOUNDATION.md`.

## Milestone tracker

| Stage | State | Evidence |
| --- | --- | --- |
| 1. Environment and walking skeleton | Not started | - |
| 2. Estimators and cross-fitting | Not started | - |
| 3. Uncertainty and diagnostics | Not started | - |
| 4. Real OBD adapter and evaluation | Not started | - |
| 5. Binary confounding sensitivity | Not started | - |
| 6. Dashboard and report polish | Not started | - |
| 7. Baseline experiments and audit | Not started | - |
| 8. Novelty and ablations | Not started | - |
| 9. Offline rehearsal and final delivery | Not started | - |

## Update this after every work session

Record the timestamp and timezone, code revision if available, changed modules, exact commands actually run, their exit states and important results, remaining failures, blocked external dependencies, and the next concrete task. Append material attempts to IMPLEMENTATION_LOG.md and scientific studies to EXPERIMENT_LOG.md. Record local milestone commits or their exact blockers, novelty progress, and offline-readiness evidence. Avoid vague entries such as "tests pass" without identifying which suite and configuration.

## Original kit blockers (historical)

No attempted implementation blockers have been observed yet. Missing local OBD data is an expected prerequisite for real-data runs, not evidence of a failed download. Do not pre-fill test success or installation success here.

## Stage 1 • 2026-12-12T13:49:42+05:30 • previous revision 72dc64e

Root /home/imran/Documents/CounterClock on existing main. Preserved README edits. Sandbox failed "bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted". Approved shell in first session, then fresh commands under automatic review. uv run --no-project --python 3.12 python scripts/doctor.py and same prefix scripts/validate_kit.py --verify-release succeeded. uv sync --all-groups replaced .venv, uv sync --python 3.12 --extra dev --extra lightgbm installed extras. Promoted jsonschema, added Typer entry and repeated uv sync --extra dev --extra lightgbm. After interruption no uv or pip active, .venv/bin/python scripts/validate_kit.py --strict passed. First lint found inline statements and Option defaults, fixed with formatting and Annotated.
pytest -q tests/test_simulator.py passed 2. countercheck simulate --config configs/smoke.yaml --output artifacts/slice then countercheck evaluate --input artifacts/slice --config configs/smoke.yaml --output artifacts/slice/evaluation then countercheck report --input artifacts/slice/evaluation succeeded. Separate oracle and IPW slice operational. Next cross-fitting and fixture parity.

## Stage 2 • 2026-12-12T13:51:09+05:30 • previous revision d117741

Native pooled logistic interaction and LightGBM predictors, group-safe cross-fitting, validated batched reductions, five methods and restricted replay. ruff format and ruff check --fix followed by pytest -q tests/test_math.py passed 5 including DR identity, fixed and factual reference, disjoint label sentinel and rejection. Legacy isolated compatibility checks tracked under stage 4. Next paired inference.

## Stage 3 • 2026-12-12T13:53:21+05:30 • previous revision d71a3da

Paired fixed/refit bootstrap, bounded IPW, schema-validated publication, diagnostics and verdict. pytest -q tests/test_inference.py passed 4. countercheck run --config configs/smoke.yaml --output artifacts/paired succeeded including HTML and PNGs. Sensitivity connection pending stage 5. Next real workflow.

## Stage 4 • 2026-12-12T13:55:19+05:30 • previous revision df24279

Stage 4 isolated .venv-obp already created, no active installer. uv pip install --dry-run --python .venv-obp/bin/python -r compat/requirements-obp.txt then uv pip install --python .venv-obp/bin/python -r compat/requirements-obp.txt 'torch @ https://download.pytorch.org/whl/cpu/torch-1.12.0%2Bcpu-cp310-cp310-linux_x86_64.whl' 'setuptools<81' 'statsmodels<0.15' 'matplotlib<3.8' succeeded. uv pip freeze --python .venv-obp/bin/python > compat/obp-linux-py310.txt and uv pip check --python .venv-obp/bin/python succeeded. .venv-obp/bin/python compat/parity.py passed all five fixture comparisons. .venv/bin/python compat/fetch_sample.py and .venv-obp/bin/python scripts/export_bts_policy.py succeeded. countercheck obd --config configs/obd.yaml --output artifacts/obd completed both. pytest -q tests/test_missing.py tests/test_obd.py 18 passed, pandas set_index deprecation fixed. Dashboard integration initially 1 failed 2 passed due to YAML parsing JSON tolerance 1e-08 as text. Config now uses JSON parser for replay. Next binary sensitivity.

## Stage 5 • 2026-12-12T13:57:20+05:30 • previous revision 84b2efe

Implemented float64 shared-weight scan and evaluator-only calibration after interrupted independent work left no solver files. pytest -q tests/test_sensitivity.py passed 3 including enumeration up to 4096 corners, fixture crossing at 4 and nominal/tipping cases. countercheck run --config configs/simpson.yaml --output artifacts/simpson passed. Next dashboard acceptance.

## Stage 6 • 2026-12-12T13:57:47+05:30 • previous revision c63b4b3

pytest -q tests/test_ui.py passed 4 after config correction. Validated cached runs, stale settings, displayed units and HTML/CSV agreement, missing data, registry of OBD results. Rehearsal now proceeds to clean install and research matrix. ruff check . found unsorted imports and nine missing strict arguments in original kit scripts.

## Stage 7 • 2026-12-12T14:01:58+05:30 • previous revision 465df27

Stage 7 verification. countercheck benchmark --config configs/coverage.yaml --output artifacts/coverage exited 143 after 509 persisted attempts. metrics.csv initially missing, same command resumed successfully to 700. Combined measured attempt time 126.2 s. UV_PROJECT_ENVIRONMENT=artifacts/clean-env uv sync --locked --python 3.12 --extra dev --extra lightgbm installed 63 packages, ignored active .venv as intended. artifacts/clean-env/bin/countercheck simulate --config configs/smoke.yaml --output artifacts/clean-demo then evaluate --config configs/smoke.yaml --input artifacts/clean-demo --output artifacts/clean-demo/evaluation and report --input artifacts/clean-demo/evaluation exited 0. cmp artifacts/paired/comparison.csv artifacts/clean-demo/evaluation/comparison.csv matched. pytest -q 38 passed. ruff check . clean after explicit strict zip and sorted kit imports. python scripts/validate_kit.py --strict initially traversed third-party markdown under clean-env (broken link url), now excludes generated artifacts and passes. Manual audit of source-only predictors, per-arm benchmark draws, before-only estimand, naive exclusions and 700 checks documented in docs/FINAL_REPORT.md. README starter edits retained outside staging. Next C01.

## Stage 8 • 2026-12-12T14:04:00+05:30 • previous revision a9e32f9

C01 risk/decision tradeoff. Reviewed primary papers linked in docs/NOVELTY_AND_ABLATIONS.md. pytest -q tests/test_ablation.py passed. python scripts/ablation.py pilot and python scripts/ablation.py final exited 0. 100 complete held-out attempts, 18.0 s. Negative result retained, fixed diagnostics unchanged. Next scoped offline rehearsal.

## Stage 9 • 2026-12-12T14:07:03+05:30 • previous revision fc15956

Ubuntu stage 9. Dev browser attempts artifacts/offline/browser-dev1 and browser-dev2 hit a DOM race then slider timeout. Fixed waits and range selectors. .venv/bin/python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 8519 --browser.gatherUsageStats false --server.headless true --server.fileWatcherType none then .venv/bin/python scripts/browser_smoke.py --url http://127.0.0.1:8519 --output artifacts/offline/browser-dev3 passed. After shutdown .venv/bin/python scripts/browser_smoke.py --report artifacts/paired/verdict.html --output artifacts/offline/report-dev1 passed.
gcc -Wall -Werror scripts/deny_tcp.c -o artifacts/offline/probe and artifacts/offline/probe .venv/bin/python -V verified EACCES on TCP connect. .venv/bin/python scripts/offline_smoke.py exited 0 with fresh/cached dd708f8606cceb58, live abstention, both OBD runs and standalone images after shutdown. artifacts/offline/check-nmtn9e0w/evidence.json records commands and exits. No global network changes. Full disconnection and PowerShell untested.
Initial audit script lint B023 corrected by binding current score frame. Final ruff check . passed, python scripts/audit_evidence.py passed 700 + 100 and three DR records, 842 artifacts indexed. python scripts/validate_kit.py --strict passed and pytest -q 39 passed. README and docs/08_DEMO_RUNBOOK.md explain scripts/run_demo.sh. Local Git used existing configured placeholder email unchanged. Prior staged whitespace warnings corrected (experiment entry stage 6 and README stage 7). Next optional presentation-machine rehearsal, obtain deployed policy history for a stronger real comparison.

## Repository preparation • 2026-12-12T14:17:10+05:30 • previous revision b5fb801

Verified the original parent and nine milestone commits with git rev-list --all --reflog and git fsck --full --strict. Reviewed committed paths, object sizes and secret-pattern matches. No credential, virtual environment, raw dataset or large artifact identified. git ls-remote --symref origin HEAD refs/heads/main returned 72dc64e. The GitHub repository API reported public visibility, so upload was paused pending clarification of the private destination. No visibility or history changes.
Prepared .gitignore, Python pin, documentation, project instructions, doctor and archived README material. Kept sources and references local. Corrected an extra trailing blank line detected by git diff --cached --check. .venv/bin/ruff check . and .venv/bin/python scripts/validate_kit.py --strict passed. The working tree and a temporary git checkout-index --all export each passed 39 tests with Python 3.12 and pytest -q. The staged export used the existing dependencies and its own src directory without local PDFs or generated data. The preparation commit follows the nine original milestones.

The owner confirmed that the public Imran067/CounterClock repository is intended and authorized a normal push of main. Private documents and generated files remain local.

# Stage 9 prompt: prepare and verify the local offline demonstration

Make the implemented CounterCheck application ready for a prepared demonstration without internet access. Work through code, local execution, evidence, and fixes. The delivered build kit begins with the application unbuilt and all offline checks `not_run`; do not convert those states into success without actual execution.

## Read and inspect

Read `AGENTS.md`, applicable nested instructions, `PROJECT_STATUS.md`, `OFFLINE_READINESS.md`, `docs/12_OFFLINE_DEMO_PROTOCOL.md`, the current README, and the architecture/UI/demo documents. Inspect the actual implementation, installed interpreter, dependency lock, local data, and produced artifacts before deciding what is ready. If the pipeline or dashboard is missing, complete its prerequisite implementation stages first. Do not make a fixture-only mock stand in for the application.

## Preparation while online

Use the same computer and operating system that will run the demo. Resolve a genuine lock if needed and install the dependencies into the project's `.venv`. Verify the actual local model backend. The planned application fits ordinary statistical models locally and does not need foundation-model downloads; this task does not configure a local LLM or offline Codex.

Prepare needed OBD files and the portable BTS policy artifact while online if the real-data demonstration is in scope. Record their provenance and hashes. Missing optional data must not prevent completing the synthetic offline workflow; retain the exact real-data gap in readiness and project status.

Make application styles, fonts, images, scripts, plots, and report assets local. Disable Streamlit usage-statistics collection for the demonstration. Keep the demo server on loopback by default. Do not add an external API, hosted asset, or network-dependent runtime repair path.

## Implement the local launch path

Implement `scripts/run_demo.sh` and `scripts/run_demo.ps1` as small launchers that find the repository root, check the appropriate installed `.venv` Python and application file, and launch Streamlit. They must fail with a useful preparation message when prerequisites are missing. Do not call `uv run`, `uv sync`, `pip install`, package updates, or data downloads from these offline launchers.

Test and document these direct fallback commands **after the app exists**:

```bash
.venv/bin/python -m streamlit run app/streamlit_app.py
```

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Use the printed localhost URL, normally `http://localhost:8501`. Preserve loopback networking so the browser can communicate with the local server.

## Implement and run a scoped offline check

Implement `scripts/offline_smoke.py` using the application's public pipeline and the installed local interpreter. Use small real computations, an isolated test-output directory, and a complete evidence log. Verify a fresh synthetic run, a distinct cached run, supported model/backend behavior, local UI flows, missing-data handling, and actual JSON/CSV/plot/HTML exports. Check that a self-contained report renders without external assets and after the app server is stopped. Preserve run provenance and numerical agreement across views.

Keep the normal Codex connection available. Prefer an existing, supported **application-only** network-denial mechanism that blocks external access for the test processes/browser context while preserving localhost. Record its precise scope and limitations. Do not switch off the device's whole network and expect Codex to keep thinking or responding. Do not modify global firewall rules, routes, DNS, or network settings without explicit authorization.

If only partial instrumentation is possible, use it for the checks it can support and label that evidence partial. A socket mock, browser-only blocking, code inspection, or lack of an observed request does not by itself establish complete offline execution. If a required isolation mechanism is unavailable, report that exact blocker; do not fabricate a passing offline log.

Prepare a manual disconnected rehearsal when necessary: finish the code and online setup, save exact commands and recovery instructions locally, and then give the user the ready sequence from the protocol. They can disconnect, run the demo, save observations, and reconnect to report results. Do not require an additional Codex response during their disconnected interval. Attribute user-reported observations correctly rather than claiming you executed them.

## Evidence and handoff

Save actual attempt logs under `artifacts/offline/`. Record exact commands, exit codes, machine/OS, interpreter, dependency/code/data identities, config/seed, network condition, covered processes, loopback behavior, fresh/cached run IDs, artifacts, and unresolved gaps.

Update `OFFLINE_READINESS.md` using only `not_run`, `verified`, `partial`, and `blocked`, with evidence for every changed row. Keep synthetic and real-data readiness separate. Update the project status and actual user launch instructions without claiming untested platforms or unexecuted flows. A prepared dependency environment, inspection-only review, or passing analytical fixture check is not a successful offline application rehearsal.

Continue fixing concrete application failures while work is possible. The handoff must state what was actually built, which offline scope was tested under what condition, the usable local commands, and the exact remaining prerequisites.

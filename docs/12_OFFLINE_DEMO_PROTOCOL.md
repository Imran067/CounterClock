# Offline application demonstration protocol

**Current state: not run. CounterCheck has not been built yet.** This document specifies preparation, implementation, and evidence for the future application. It does not certify the delivered instruction kit as an offline application. Track actual results in [OFFLINE_READINESS.md](../OFFLINE_READINESS.md).

## 1. Define the offline scope

The intended demonstration is CounterCheck running on the user's computer with its Python environment, data, computations, browser interface, and exported reports available locally. Its synthetic simulator, estimators, fitted statistical models, sensitivity analysis, and report generation must not require an internet connection once preparation is complete.

The ordinary Codex service still needs its network connection while helping build and test the project. This kit does not configure an offline coding model, a local LLM, or replacement Codex authentication. **Do not disconnect the entire device and expect Codex to continue working.** Test the application's network independence separately, or give the user written instructions for a manual disconnected rehearsal after the code and commands are ready.

CounterCheck does not need downloadable foundation-model weights for its planned statistical application. LightGBM and logistic regression fit local models from the supplied/generated observations. Install the selected Python dependencies during preparation. An explicitly added model or remote service would change this scope and require a new readiness review.

## 2. Prepare on the same machine while online

Before attempting the offline rehearsal, Codex must complete these steps and record their actual outcomes:

1. Build the application and complete the relevant numerical and workflow gates. A fixture verifier is not a replacement for the implemented pipeline or dashboard.
2. Resolve and record a genuine dependency lock, create the project's `.venv`, and install the runtime dependencies on the **same machine and operating system** used for the demo. Install LightGBM if that is the recorded backend; otherwise record the actual fallback. A copied virtual environment from another platform is not a verified installation.
3. Launch and exercise the application using that virtual environment. Confirm imports, the actual model backend, and writable local output paths. Record the Python/dependency versions and code identity.
4. Keep all needed configs, fonts, styles, images, plots, and application assets local. Configure Streamlit's usage-statistics collection off for the demonstration. Remove runtime dependencies on external CDNs, hosted fonts, remote images, remote JavaScript, tracking endpoints, or an external API.
5. If real-data demonstration is in scope, obtain and prepare the required OBD files while online, retaining their source and hashes. Prepare the optional BTS probability table and matching metadata before the offline test. The main application must read that portable local artifact without importing the legacy OBP environment or reconstructing it over the network.
6. Generate at least one genuine saved demonstration run and self-contained HTML export as a fallback. Preserve its original run timestamp and code/config/data identity. Label a cached result as cached; an offline live-run test must also include a fresh uncached synthetic computation.
7. Save the exact launch, smoke-test, stop, and recovery commands in the README/runbook and readiness ledger before asking the user to disconnect anything.

Installation and data acquisition can need internet access. Complete them before testing. Do not claim that an empty package cache or an uninstalled environment can be repaired offline. A wheelhouse or portable installer is optional extra work and must be verified separately if provided.

## 3. Launch using the existing environment

The following commands are for **after the application has actually been implemented and installed**. Run them from the CounterCheck repository root. They do not install or synchronize dependencies.

### macOS or Linux

```bash
.venv/bin/python -m streamlit run app/streamlit_app.py
```

### Windows PowerShell

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`. A browser connecting to a server on the same computer uses loopback networking; this can work without internet access. Preserve loopback traffic during an application-only network-denial test. Configure the demo server to bind to `127.0.0.1` unless a separately requested local-network demo needs another address.

Codex should implement convenient `scripts/run_demo.sh` and `scripts/run_demo.ps1` wrappers around the appropriate local `.venv` Python command. Each wrapper should resolve the repository root from its own location, check that the interpreter and app file exist, start the app, and return an actionable error if preparation is incomplete. It must not invoke `uv sync`, `uv run`, `pip install`, a package update, an automatic data download, or an internet-requiring repair step. These wrapper files are **implementation targets**, not existing runnable features of this kit.

The direct commands above remain the transparent fallback. Dependency managers are useful during online preparation; a launch through the already installed interpreter avoids an implicit resolve/sync during the offline demonstration.

## 4. Automated application-only test

Prefer an isolation mechanism already supported by the development environment that can deny external network access to the application/test processes while preserving their loopback traffic and Codex's own connection. Apply it only within the test scope. **Do not change the operating system firewall, routes, DNS settings, Wi-Fi configuration, or other global networking without explicit user authorization.**

Implement a planned `scripts/offline_smoke.py` test driver once the application exists. It should:

- Use the installed `.venv` interpreter and local files, with bounded rows/replicates and an isolated output directory.
- Record exactly how external access is denied, which processes are covered, whether loopback is permitted, and any limitations of the mechanism.
- Start a fresh app process; run a new synthetic analysis with a recorded seed/configuration; exercise a cached result separately; and generate local JSON, CSV, plots, and a self-contained HTML report.
- Verify the result schema, real computation provenance, expected local artifacts, and agreement between exported and displayed numbers. An analytically correct fixture alone cannot pass this workflow check.
- Exercise the browser interface against localhost, including a control change followed by Run, an explanatory error/no-verdict case, and missing-OBD behavior. Check browser requests as well as server-side activity for external dependencies.
- Confirm that the exported HTML renders without fetching external assets and that viewing a saved report does not need the Python server to remain running.
- Stop only the processes it created, preserve diagnostic logs, and return a nonzero exit code for failed required checks.

The proposed invocation, **after that script is implemented**, is:

```bash
.venv/bin/python scripts/offline_smoke.py
```

On Windows PowerShell, use:

```powershell
.\.venv\Scripts\python.exe scripts/offline_smoke.py
```

The script must not pretend to create an isolation guarantee it does not have. A Python-level socket mock, blocked browser requests alone, an empty application access log, or code inspection can test useful pieces but may miss other processes or native-library networking. Record the actual coverage. If the available mechanism cannot demonstrate the required scope, mark that part `partial` or `blocked` and prepare the manual rehearsal below. Never convert inspection-only evidence into “offline passed.”

## 5. Manual disconnected rehearsal

Use this when a complete application-only test is unavailable or when the user wants to rehearse the actual presentation setup. First finish online preparation, save these instructions locally, and provide the user with the ready commands. Do not require further Codex responses while the device is disconnected.

The user can then:

1. Close the prior demo process, save the preparation state, and disconnect the demo computer from the internet using its normal controls.
2. Launch CounterCheck with the appropriate direct `.venv` command above. Open its localhost URL; do not browse to an external hosted app.
3. Run the small synthetic preset from a fresh app process, change its seed, and run it again. Confirm a new run record is produced rather than relabeling a cached result.
4. Check the estimator/diagnostic/sensitivity views supported by that run. Open a saved result separately and confirm it remains labeled with its original provenance.
5. Export the report and data. Open the self-contained HTML locally, including after stopping the app, and inspect plots and styles.
6. If local OBD data and any required BTS table were prepared, execute or open the declared real-data workflow. Otherwise confirm the app explains the missing data without attempting a download; keep the real-data readiness item unverified.
7. Save screenshots or logs where useful, note the exact network condition and failures, and reconnect when ready to report the outcome to Codex.

A user-reported successful manual rehearsal is evidence only for the named machine, code/data versions, commands, and flows. Record that it was observed by the user; do not describe it as a test the agent executed or personally observed.

## 6. Evidence and acceptance

Write an actual smoke/rehearsal log under `artifacts/offline/` after running checks. Include:

| Evidence | Required detail |
| --- | --- |
| Execution identity | Date/time with timezone, operating system, Python path/version, dependency lock hash or exact dependency snapshot, code revision/hash. |
| Inputs | Config and seed, local data and BTS-table identities/hashes where used, new versus cached run identity. |
| Network condition | Application-only denial or user-managed disconnect, exact mechanism, covered processes, loopback behavior, and known gaps. |
| Commands | Exact commands actually run, exit codes, launched/stopped processes, output paths, and observed errors. |
| Demonstrated behavior | Fresh synthetic computation, localhost UI, supported model backend, exports, cached fallback, missing-data behavior, and optional OBD scope. |
| Result | `not_run`, `verified`, `partial`, or `blocked`, with an explanation for every incomplete flow. |

An offline result is **verified** only for its explicitly tested scope. If synthetic execution is verified but the promised real-data demonstration is not, report those separate facts and keep the broader readiness `partial`. A missing implementation or an unattempted rehearsal stays `not_run`; it is not silently upgraded because the design appears local.

Update [OFFLINE_READINESS.md](../OFFLINE_READINESS.md) with evidence rather than replacing its pending rows with optimistic assertions. Keep the online build workflow and the offline application demonstration distinct throughout the final report.

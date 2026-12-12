# Offline rehearsal on Ubuntu

**Overall status is partial.** Application TCP restrictions and browser checks passed. A device-wide disconnected presentation and Windows execution remain unobserved.

## Automated check on 12 December 2026

From /home/imran/Documents/CounterClock, `.venv/bin/python scripts/offline_smoke.py` exited 0 at 08:34:34 UTC after starting at 08:34:11. [Command record](artifacts/offline/check-nmtn9e0w/evidence.json) includes interpreter, machine, source and dependency lock hashes, data identities, output IDs and process exits. [Application log](artifacts/offline/check-nmtn9e0w/commands.log), [server log](artifacts/offline/check-nmtn9e0w/server.log), [browser evidence](artifacts/offline/check-nmtn9e0w/browser/evidence.json) and [standalone evidence](artifacts/offline/check-nmtn9e0w/standalone/evidence.json) accompany the run.

The Linux Landlock helper denied outbound TCP connect calls for each launched app, test and server process and descendants. A loopback connection probe required EACCES before execution. Local inbound HTTP and WebSocket traffic remained available. This does not restrict UDP or every possible network channel. The driver and Chrome were separate. A temporary Chrome profile used a local failing proxy for external traffic, external name resolution restrictions, disabled QUIC and inspected-page request interception. Only local page requests were observed. This browser check does not prove absence of background network traffic. No machine networking changes were made.

| Items | Status | Observations |
|---|---|---|
| O01–02 | verified | Python 3.12.16 on Linux x86-64, prepared .venv and separate clean lock installation, numerical and UI tests passed. |
| O03 | verified on Ubuntu | scripts/run_demo.sh started on 127.0.0.1:40075 and stopped with exit 0. PowerShell wrapper untested. |
| O04, O06 | verified within scope | Logistic smoke 041f913a87319307, local LightGBM for Simpson and OBD. Seed 2026. |
| O05, O09 | verified within scope | Chrome 139.0.7258.66 changed heavy fraction .2 to .25 with keyboard. Fresh and cached dd708f8606cceb58 displayed +2.60 and −0.97 pp. Hidden controls triggered abstention. 169 allowed page requests, no attempted external fetches, one local WebSocket. [Screenshot](artifacts/offline/check-nmtn9e0w/browser/fresh.png). |
| O07 | partial | Inspected app pages and exports worked within the stated restrictions. Broader traffic isolation untested. |
| O08 | verified within scope | Strict JSON, CSV and SHA checks succeeded. After server shutdown Chrome opened [the local card](artifacts/offline/check-nmtn9e0w/smoke/verdict.html), matched run ID and effect, loaded all three images. |
| O10 | verified in AppTest and CLI | Five tests including missing inputs and synthetic usability passed under TCP restriction. The real browser had actual data available. |
| O11–12 | verified for official sample | Local reruns 320534cf16f0a5b0 and 5bf012ef05d6cc7d completed. Browser viewed prepared reports 7060c7bfaa2456f0 and dadee24d2d168e53. Sparse data and BTS mismatch still prevent reliable verdicts. |
| O13 | verified | Driver creates a fresh directory each time. Requires gcc, Linux Landlock TCP support, prepared dev environment, Chrome or Chromium, sample data and export for the full check. |
| O14 | not_run | Manual disconnected presentation below remains pending. |

## Manual rehearsal and recovery

1. While connected prepare dependencies using README.md. Confirm the saved [default card](artifacts/simpson/verdict.html) opens. Save these steps locally.
2. For a later manual device test, disconnect normally and use the saved instructions without a hosted session. From the repository root run `scripts/run_demo.sh` or `.venv/bin/python -m streamlit run app/streamlit_app.py`. Open http://127.0.0.1:8501. For a port conflict use `scripts/run_demo.sh --server.port 8510` and the new URL.
3. Select Quick check and run, then change seed and run again. Check the timestamp, diagnostics, sensitivity and exports. Repeat identical settings for the cached label. Open Saved synthetic run and both Real-data evaluation directions. Record any errors.
4. Stop with Ctrl+C. Open the downloaded HTML in the browser. If startup fails use the saved card. Restore connectivity before repairing dependencies with the locked README command. Record the conditions and outcome before upgrading readiness.

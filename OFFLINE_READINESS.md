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

## Expanded rehearsal • 16 December 2026 IST

On the prepared Ubuntu machine, `.venv/bin/python scripts/offline_smoke.py` exited 0 from 00:49:10 to 00:49:33 IST. The [driver record](artifacts/offline/check-_fko4z66/evidence.json), [browser log](artifacts/offline/check-_fko4z66/browser/evidence.json) and [standalone log](artifacts/offline/check-_fko4z66/standalone/evidence.json) record Python 3.12.16 and Chrome 139.0.7258.66 under the same scoped controls described above. Seven restricted tests passed. The CLI reran the smoke case and both sample directions. The browser observed fresh and cached b369b59472a575d4, injected-confounding abstention, both saved sample directions, [full women BTS → Random](artifacts/offline/check-_fko4z66/browser/full_release.png) 2d63f59b253e0b9e and [Study results](artifacts/offline/check-_fko4z66/browser/study_results.txt) including the new limitations and download control. All six saved full comparisons were also checked via restricted AppTest. The full corpus was not recomputed in this rehearsal.

There were 178 allowed browser fetches and one localhost WebSocket. No inspected external origins were blocked or observed. The server stopped with exit 0 and the standalone card loaded all three images. The additional isolated namespace probe failed with `unshare: write failed /proc/self/uid_map: Operation not permitted`. No host network changes. O07 remains partial and O14 remains unobserved. During the manual rehearsal above, also open Study results, save the Markdown and verify the last table with the server stopped.

# Optional legacy OBP environment

The main app uses Python 3.12 and native estimators. This separate environment is for OBP parity checks and a compact BTS probability-table export. It must not be activated or imported implicitly by the main application.

The submitted abstract named `obp==0.5.7`. Published release metadata and the repository's current development metadata do not provide identical installation constraints. **This kit does not claim a verified installation.** Codex must resolve the exact release on the local platform, inspect its actual requirements, import it, test the required methods, and save the resolved packages and provenance. See [the OBD protocol](../docs/05_OBD_PROTOCOL.md).

With an installed uv executable, the intended isolated setup is:

```bash
uv venv --python 3.10 .venv-obp
uv pip install --python .venv-obp/bin/python -r compat/requirements-obp.txt
```

On Windows, use `.venv-obp/Scripts/python.exe` for the interpreter path. These are setup commands to attempt, not evidence that the package has been installed. Never install legacy dependencies into the core environment to fix an import error. If the solve fails, record the full error and continue core work. Check the exact released metadata before changing the legacy Python version.

When the environment is verified, implement `scripts/export_bts_policy.py`. It writes a compact probability table plus the canonical action order, position order, campaign, seed, Monte Carlo count, prior identity/hash, and package versions. The main application validates and reads the portable artifact; it never imports the legacy package.

Do not invent an export when the environment or prior is unavailable. The Random-to-BTS benchmark then remains blocked, and its status must be shown. A small identical-array native/OBP estimator check is useful additional evidence, but does not replace mathematical fixtures or identification assumptions.

# Start here: final CounterCheck Codex kit

This is the final instruction pack for building CounterCheck locally. It includes the Git checkpoint, attempt journal, novelty investigation, and offline-demo requirements discussed with the user. **The application is not implemented yet.** Local Codex performs that work using this folder.

Keep internet available while normal hosted Codex builds and researches. The completed application is intended to run offline after its dependencies and inputs are prepared; `OFFLINE_READINESS.md` starts at `not_run` and must be updated from evidence.

## Step 1: download and extract

Extract the entire `CounterCheck_Final_Codex_Kit.zip`. Open the inner folder named `countercheck-codex-kit`, the one containing `AGENTS.md`, `MASTER_PROMPT.md`, and `pyproject.toml`.

Use a fresh folder for a new build. If you already have implementation work from an earlier kit, keep that repository and ask Codex to integrate the revised instructions without overwriting code or user changes. Do not extract over valuable existing work indiscriminately.

## Step 2: prepare the tools once

You need Git, Codex, and uv. uv can install the project's Python 3.12 interpreter, so no separate Python installer is required for this route.

| Tool | Setup |
| --- | --- |
| Git | Install using the [official Git instructions](https://git-scm.com/install/), or keep your existing installation. |
| Codex | Use the [official Codex CLI setup](https://developers.openai.com/codex/cli), or an already installed Codex IDE extension. |
| uv | Use the [official uv installation guide](https://docs.astral.sh/uv/getting-started/installation/). |

If you already have Node.js and npm, the npm route for Codex is:

```bash
npm install -g @openai/codex
```

Node.js is needed only for that installation route. You do not need a Node application or JavaScript frontend for CounterCheck.

For uv, choose the command for your operating system. Windows with WinGet:

```powershell
winget install --id=astral-sh.uv -e
```

macOS or Linux, using the official installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Reopen your terminal after installing tools if their commands are not found. These steps download software. They are user setup instructions, not commands that this delivered kit has already run on your computer.

## Step 3: open the project terminal and check the kit

Open a terminal inside the extracted project folder. If your terminal is in its parent directory, run:

```bash
cd countercheck-codex-kit
```

Verify the tools and install/find Python 3.12:

```bash
git --version
uv --version
codex --version
uv python install 3.12
```

If you use only the IDE extension, the `codex --version` check is optional; open this exact folder in the IDE instead.

Run the kit checks without installing the project's scientific dependencies:

```bash
uv run --no-project --python 3.12 python scripts/doctor.py
uv run --no-project --python 3.12 python scripts/validate_kit.py --verify-release
```

`--no-project` avoids resolving/installing the unbuilt application simply to check the kit. A message that YAML or JSON Schema validation was skipped because optional packages are absent is expected before development dependencies are installed. The numerical fixtures and source/release hash checks still run. After Stage 1, Codex must run the strict check too.

`--verify-release` checks the original downloaded bytes. Use it before Codex changes files. Intentional implementation edits will naturally change release hashes; ordinary validation and actual application tests remain separate.

If you already have Python available and prefer it, `python scripts/validate_kit.py --verify-release` also works; use your platform's actual Python command. The uv route avoids differences between `python`, `python3`, and Windows' `py` launcher.

## Step 4: start Codex

From the project root:

```bash
codex --sandbox workspace-write --ask-for-approval on-request --search
```

Complete its normal sign-in if requested. `--search` enables live web research; package downloads and Git operations still follow your actual permissions. Use `/status` and `/permissions` to inspect the local setup. This instruction pack does not weaken or replace the sandbox.

In the IDE extension, open this project folder and use its normal editing permissions and available web-search capability. The same prompt below applies. Do not create another nested project folder.

## Step 5: paste this one launch prompt

```text
Read START_HERE.md, AGENTS.md, MASTER_PROMPT.md, PLANS.md,
PROJECT_STATUS.md, DECISIONS.md, IMPLEMENTATION_LOG.md, and EXPERIMENT_LOG.md.

Build CounterCheck in this project folder through all nine stages.
Execute the implementation and verification; do not stop at a plan.

Follow the persistent instructions for local Git milestone commits,
append-only attempt and experiment journals, the bounded novelty
investigation, and evidence-based offline readiness. Preserve existing work.

Resolve and verify the environment locally. Use the supplied analytical
fixtures, keep oracle information out of learners, and keep real-data
benchmarks and unsupported analyses labeled honestly.

Continue independent tasks around concrete blockers. Update the status and
journals after each milestone. Finish with actual results, working launch
commands, commit history or blockers, novelty conclusions, offline-readiness
status, and all remaining limitations.
```

The root instructions already contain these policies. You do not need to paste earlier chat addenda again or manually paste each phase prompt unless you want to control a specific stage.

## Step 6: let Codex implement and watch the evidence

Codex should first inspect the workspace and Git status, set up the Python environment, and create a small working synthetic pipeline. It then completes estimators, uncertainty, OBD integration, sensitivity, dashboard, baseline evaluation, novelty work, and offline rehearsal.

Stage 1 owns the real dependency resolution. Its planned command is:

```bash
uv sync --python 3.12 --extra dev --extra lightgbm
```

You do not need to run it before starting Codex. If the optional LightGBM extra cannot install, Codex must use and document the specified fallback, keep that requirement visible, and continue. No dependency lock is fabricated in this kit.

For Git, Codex inspects existing repository ownership and creates local checkpoints after verified milestones. If author identity is missing, it needs the actual name/email you choose for commits. It must not invent those values. If the normal permission flow blocks a Git operation, it records the blocker and continues independent work. It does not push to GitHub.

Check these files during development:

| File | What you should see |
| --- | --- |
| `PROJECT_STATUS.md` | Current completed/unfinished stages and next action. |
| `IMPLEMENTATION_LOG.md` | What was attempted, commands, outcomes, errors, conclusions, and next steps. |
| `EXPERIMENT_LOG.md` | Registered hypotheses, comparisons, measurements, and scientific conclusions. |
| `docs/NOVELTY_AND_ABLATIONS.md` | Prior-work review, candidates, evidence, and justified originality claims or negative findings. |
| `OFFLINE_READINESS.md` | Actual offline checks, tested conditions, and pending items. |

## Step 7: resume if the session ends

Run Codex again in the same folder. You can use `codex resume --last` if the last session is the one you want, or start a fresh session and paste:

```text
Read AGENTS.md and prompts/RESUME.md. Inspect PROJECT_STATUS.md,
IMPLEMENTATION_LOG.md, EXPERIMENT_LOG.md, Git state, and actual code.
Continue from the next incomplete gate through all remaining stages.
Preserve completed work and keep the journals and local checkpoints current.
```

Do not restart the project or rerun large matching experiments merely because the chat session changed.

## Step 8: launch the completed app

Run application commands only after Codex has implemented them and verified the paths. The agreed dashboard interface is:

```bash
uv run streamlit run app/streamlit_app.py
```

For an already prepared offline environment, avoid package synchronization and call the installed interpreter directly. macOS/Linux:

```bash
.venv/bin/python -m streamlit run app/streamlit_app.py
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Open the local URL printed by Streamlit. A localhost dashboard does not need public internet once its environment and assets are available. Follow the exact verified launchers and commands Codex records; do not assume the above target exists before the build.

## Step 9: rehearse the offline demonstration

Normal hosted Codex needs connectivity while reasoning. Keep its connection available while it prepares tests, scripts, dependencies, and data. It can test an application-only network restriction when supported, or leave saved commands for you to run manually with Wi-Fi/network disconnected later.

Check the finished synthetic demo, exported reports, and any predownloaded real-data analysis under the recorded conditions. Preserve localhost access. Do not accept code inspection or a successful online run as proof of offline readiness. Follow `docs/12_OFFLINE_DEMO_PROTOCOL.md` and update the readiness record with the actual outcome.

## What this ZIP already verifies

Read [KIT_VALIDATION.md](KIT_VALIDATION.md). The pack and its independent mathematical fixtures have been checked. The application, local package solve, real OBD runs, new research findings, and offline demonstration are future implementation/verification tasks, all initially marked accordingly.

# Resume prompt: continue CounterCheck from its real state

Resume implementation of CounterCheck in this repository. The objective remains the full project described by `MASTER_PROMPT.md` and `PLANS.md`, unless the user's latest message explicitly narrows it. Continue working on actual files and validating outcomes; do not restart the project, repeat a completed plan, or ask for routine permissions.

## Reconstruct the state

Read `AGENTS.md`, `PROJECT_STATUS.md`, `PLANS.md`, `DECISIONS.md`, `IMPLEMENTATION_LOG.md`, and `EXPERIMENT_LOG.md`. Inspect `docs/NOVELTY_AND_ABLATIONS.md` and `OFFLINE_READINESS.md` for unfinished final-stage work. Read applicable nested instructions and the specifications for the next unfinished stage. Inspect the real code, dependency lock, current configuration, artifacts, recorded commands, and version-control status when available. Preserve existing and uncommitted user work. Status documents are useful evidence, but verify important claims against files and command outputs.

Identify the earliest unmet completion gate and any concrete blockers. Do not rerun expensive successful experiments merely because this is a new session. Reuse results only when their code, configuration, data, and provenance still apply. If the previous session ended mid-edit or with a failure, diagnose that state before adding new features.

## Continue

Execute the next concrete implementation step and its smallest meaningful checks. Fix discovered issues and continue through the remaining feasible gates. Read the corresponding stage prompt when useful; retain the central contracts rather than recreating alternate methods from memory. All documented CLI commands are interface targets until the code actually implements and verifies them.

If one requirement depends on unavailable external data or a missing capability, document the exact block and complete independent work. Do not substitute synthetic data under a real-data label, hide failures, invent outputs, or use an unavailable component to justify stopping all progress.

## Leave a usable handoff

Update `PROJECT_STATUS.md` with what changed, exact commands actually run, their outcomes, artifact paths, current failures/blockers, and the next executable step. Record consequential default/method changes in `DECISIONS.md` and keep README commands accurate. If context is running out, preserve enough detail to continue the same work without starting over. Finish with an honest account of verified scope and what remains.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

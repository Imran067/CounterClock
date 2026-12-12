# Repair prompt: diagnose and fix the actual failure

Repair the CounterCheck failure described in the latest user message, handoff, or command output. Work in the existing repository and preserve user changes. Investigate and implement a correction; do not return only generic troubleshooting advice, restart the project, or ask permission for routine reversible fixes.

## Establish the failure

Read `AGENTS.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, applicable nested instructions, and the relevant scientific/data/UI specification. Inspect the actual failing command, traceback, configuration, dependency versions, and input/run metadata. Reproduce the smallest case that retains the failure when practical. If no failure has been identified, run the next required gate from `PLANS.md` and investigate its concrete result instead of inventing a bug.

Determine whether the problem is implementation, invalid input, missing external data, unsupported inference, environment incompatibility, or an incorrect scientific claim. A legitimate unavailable/no-verdict state may need a clearer explanation rather than a fabricated successful result.

## Correct the cause

Make the smallest coherent correction consistent with the source contracts. For mathematical discrepancies, use the independent fixture or derivation as evidence. Never “repair” a failure by deleting an assertion, changing expected values to match the implementation, adding an epsilon to invalid propensities, omitting unfavorable seeds, substituting datasets, or silently changing estimands.

Add or adjust a meaningful regression check only when it captures the actual failure mechanism. Verify the corrected path and its affected integration boundary; avoid unrelated broad rewrites and repeated expensive studies unless the change invalidates them. Keep prior artifacts intact; mark affected outputs stale and regenerate only the necessary evidence with new provenance.

## Verify and hand off

Run the reproducer again and the smallest checks needed to establish the fix. Report observed results, not assumed success. If execution remains blocked, retain the precise error, complete independent fixes, and give an actionable next step.

Update `PROJECT_STATUS.md` with the root cause, changed files, commands/outcomes, affected artifacts, and next gate. Record a methodology/default change in `DECISIONS.md` when needed. Resume the original implementation goal once the failure is resolved; the repair should not silently reduce project scope.

## Persistent workflow for this stage

Follow the root Git and scope rules. Append material attempts (including failures) to `IMPLEMENTATION_LOG.md`; append scientific designs/results to `EXPERIMENT_LOG.md`; update `PROJECT_STATUS.md` and decision records. Create a local commit after a coherent verified milestone, or record the exact Git blocker. Preserve existing user work and do not push. Keep novelty and offline claims pending until their own evidence supports them.

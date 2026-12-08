# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-05 close-out re-check (uncommitted over eb8cfe6): M1, M2, SEC-005 APPROVED.
  M3 (false data-disclosure docs in USER_GUIDE/README/ARCH) goes to Oracle in groom,
  before the commit.
- Evidence: Neo's 202 passed/1 skip; build.out lint PASSED, no source newer than it.
  Offline mock-transport probe in a fresh process with hostile env: Jev URL pinned,
  no dictation in log. OPENAI_LOG=debug (openai 3.64.0) did not log the body either.
- First diff of each box still runs on the GTK thread, and Best recomputes all once
  when scores arrive (synthetic: 3k chars 0.67 s, 6k 3.0 s per pass). Backlog.
- CleanupError now lives in cleanup_error.py (cleanup.py re-exports it).
- Owner rule: fail loud (only FileNotFoundError is "no file").
- Owner rejected a watchdog fallback for the release bug; never propose one.
- Earlier (2026-12-02): SEC-004, cleanup never deletes committed document text.

- 2026-12-07 review: "clear Output text on Super+Z" APPROVED. A queued start clears
  when the old stream has closed (correct: its last words are drained first).
  Owner: do not use stash@{0}. Asked Neo to simplify transcript.py before commit.

## Current Task
**Status:** Output text clear-on-start review complete: approved (2026-12-07)
**Assigned to:** Morpheus
**Started:** 2026-12-05

### Progress
- [x] Re-review M1, M2, SEC-005 fixes.

### Blockers
None

### Oracle Consultations
ADR candidates handed over: multi-model Best/First; data egress; hold release via
IBus (amends ADR-0006, SEC-001); shared rubric; names file; sentence mode removal;
fail-loud settings/names errors (cleanup_error.py).

## Next Steps
### Immediate Next Action
Oracle grooms docs (M3, new error behavior, SEC-006, cleanup_error.py in ARCH),
then commit/push. Nothing further needed from Morpheus for this close-out.

### Waiting On
Oracle

### Planned Work
- [ ] Backlog: diff off the GTK thread / cache by (text, cleaned); model_choice.py
  silent Codex fallback when unreadable (same fail-loud rule); non-atomic models-off
  write; broken names.txt symlink reads as no file; codex lock wait vs deadline;
  superseded Best wait blocks next cleanup; stale verdict on model switch; silent skip
  of not-set-up models; log exception type in model_race; tests read real names.txt;
  import CleanupError from cleanup_error everywhere; extract cleanup contract from
  cleanup.py, box formatting from comparison.py, model wiring from main.py.

---
*Last updated: 2026-12-05*

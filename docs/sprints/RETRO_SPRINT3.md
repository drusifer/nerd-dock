# Sprint 3 retrospective

Recorded 2026-12-05 by Mouse from `agents/CHAT.md`, the persona states and reports under
`agents/`, `docs/LESSONS.md` and `docs/sprints/`. The roles did not meet; each row is Mouse's
summary of that role's records, and the changes are proposals, not agreed actions.

**Owner's feedback:** "that's working really well ... good job everyone".

## Team-wide

- **Went well:** the owner got working features quickly and steered them from live use. Close-out
  reviews found real problems, the blockers were fixed with tests, and the rechecks passed.
- **Planning gates were skipped.** Sprint Stage 1 was not run, there are no Sprint 3 stories,
  and ADRs were written after the code.
- **Reviews came too late.** The close-out findings (Trin D1 to D6, Morpheus M1 to M3, Switch
  SEC-005 to SEC-008, Smith B38 to B44) were recorded only after the build was done, with tests
  and lint already passing. **Change:** review each increment before starting the next.
- **Owner correction, fallback instead of fix:** a watchdog was considered for the hold-to-talk
  release and the owner rejected it. **Change:** fix the cause; ask before adding any fallback.
- **Owner correction, musing treated as a request:** thinking aloud about spoken punctuation led
  to a prompt change. **Change:** answer, ask, and change only on a clear request.

## By role

| Role | Went well | Change |
|---|---|---|
| Cypher | No Sprint 3 report | Write short stories before or during the work (Trin: none exist; Oracle: PRD is stale, B35); prioritize B1 |
| Morpheus | Review caught the GTK-thread freeze, silent read errors and false data-sharing docs; recheck approved | Review while building; clear the structure debt (B30) |
| Neo | Live probes before claims; close-out blockers fixed with tests (202 pass, 1 skip) | No silent defaults (B1 remains); time UI paths with long text |
| Trin | UAT failed on D1; 14 of 14 reverted fixes were caught | Make tests independent of the owner's `names.txt` (G6); cover `main.py` wiring (G2) |
| Switch | No blocking findings; secret scans clean; ad hoc dependency audit clean | Review when a new recipient of dictation is added; lock and audit Python dependencies (SEC-007) |
| Tank | Isolated rebuild conforms | `setup` can be satisfied from `~/.local` (B31); fix the SDLC extension claim (B34) |
| Oracle | Docs brought in line with code; ADRs, lessons and backlog recorded | Update privacy and architecture text with each change, not at close |
| Smith | Offline probes found B38, a misleading "not set up" message | Test live; this approval did not |
| Mouse | One backlog and this close record | The board still showed Sprint 2 (B37) and no phase markers were posted; open a board and marker at sprint start, even for owner-driven work |

## Limits of the evidence

- Trin and Smith did not run the app; no real Jev calls were made in UAT. Live behavior rests on
  the owner's report and Neo's earlier probes of single models.
- Switch's review predates the close-out fixes, and no later Switch verdict is recorded.
- No velocity: tasks were not planned or sized.

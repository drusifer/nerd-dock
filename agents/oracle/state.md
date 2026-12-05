# Oracle State

## Context
- 2026-12-05 Sprint 3 close groom of the uncommitted tree on eb8cfe6: README, ARCH and
  USER_GUIDE brought in line with code (Morpheus M3 and stale list, SEC-006 wording,
  Neo's error behavior). ADR-0008..0013, four lessons, `docs/sprints/BACKLOG_SPRINT3.md`.
- B1 (high): `model_choice.py` silently uses Codex when the saved choice is unreadable;
  disclosed in the user guide and ARCH until fixed.
- Gaps: owner's reason for removing sentence-by-sentence is not recorded (ADR-0012);
  the "musing is not a go-ahead" incident is not recorded (lesson fails WHAT).
- SDLC rubric TRUE fails: section 1 describes a Shell extension that does not exist (Tank).
- No source, SDLC, release note, version or git changes. CHAT not archived.
- Earlier (2026-12-02): SEC-004, no committed-text deletion; Sprint 2 history in
  `agents/chat_archive/CHAT_SPRINT_2.md`.

## Current Task
**Status:** Sprint 3 groom complete (100%)
**Assigned to:** Oracle
**Started:** 2026-12-05

### Progress
- [x] Docs groom, ADRs, lessons, backlog; links and anchors checked; no rubric blocks.

### Blockers
None

## Next Steps
### Immediate Next Action
Conductor commits and pushes (owner asked), then Cypher `*pm launch SPRINT_3`.

### Waiting On
Launch post.

### Planned Work
- [ ] After launch: `*ora report SPRINT_3` (archives and resets CHAT.md).
- [ ] If the owner supplies them: add ADR-0012 reason and the lesson's incident sentence.

---
*Last updated: 2026-12-05*

# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- Sprint 2 architecture/ADR-0007 revised after SEC-004: cleanup-on visible native
  owned preedit then one corrected/original commit; cleanup-off commits immediately.
- Cached surrounding-text cannot authorize deletion in actual GTK clients. Native
  document deletion path must be removed, not guarded with more stale checks.
- Root owns CleanupMode/main/UI integration; separate agents own agy backend and
  IBus rewrite. Contracts use 32k input/64k result, 20s, one active + latest pending.
- agy is an optional external runtime prerequisite: Tank Phase 0 records it,
  with no download/build-system change. No source control action authorized.

## Current Task
**Status:** Final source review APPROVE; revised architecture and SEC004 fix verified
**Assigned to:** Morpheus
**Started:** 2026-12-02

### Task Description
Complete architecture and later review root task.md against PLAN rubric.

### Progress
- [x] Trace current main/Dictation/IBus/actions boundaries.
- [x] Write bounded flow, failure/security contract, ADR and SDLC impact.
- [x] Smith Gate 2 and Switch design gate approved with runtime evidence pending.
- [x] PLAN: SIZE=A GATE=A VERIF=A ALIGN=A OWNER=A LEVEL=A; board approved.
- [x] Runtime SEC-004 triggers architecture correction preserving owner's visible
  words; window/help must explain native preview timing rather than hide the change.
- [x] Execution findings/code review complete; no source blocker remains.
- [x] Final source code review APPROVE after8-scenario Trin UAT and Switch phase2/4
  clearance. See sprint2_code_review.md. No cached document deletion remains.

### Blockers
None

### Oracle Consultations
None yet

## Next Steps
### Immediate Next Action
Smith reviews native-preview UX, Switch reviews revised design, then Neo removes
cached deletion and real GTK probes verify corrected/original exactly-once commit.
Only final test/lint/security/UAT evidence can close SEC-004 and source acceptance.
Those gates are now complete for source scope. Next: Tank/Oracle/Smith/Mouse/Cypher
source closeout, with install/release/commit/push explicitly separate.

### Waiting On
None

### Planned Work
- [ ] No planned work

---
*Last updated: 2026-12-02*

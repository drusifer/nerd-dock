# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-08: Sprint 4 (`REQ-PROMPT-1: Prompt command`) Phase 3 / final coding phase code review (`*lead review phase-3`, Task 3.6) **APPROVED** (`rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`).
  - Verified full Phase 3 diff (`nerd_dock/cleanup_mode.py`, `nerd_dock/transcript_view.py`, `nerd_dock/window.py`, `nerd_dock/app.py`, `docs/USER_GUIDE.md`, and tests) plus holistic cross-module check across all 15 Sprint 4 modules against `docs/sprints/ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, Smith Gate 2 Notes #1–#3, `SEC-009`, and `SEC-010`.
  - Prior Phase 3 gates confirmed: Trin UAT PASS (4/4 Phase 3, 15/15 cumulative Sprint 4 scenarios in `docs/sprints/UAT_PLAN_SPRINT4.md`; `325 passed, 1 skipped`, 90% cov, lint 10.00/10, real-GTK fit/scroll/Compare & isolated integration probes green); Switch Gate 5a CLEAR (`security gate (phase 3): No blocking findings`, `SEC-009` Fixed, `SEC-010` Fixed, `bandit` clean, `gitleaks` 0 leaks).
  - Holistic Sprint 4 checks:
    - All 7 `clean()` implementations share identical signature `clean(self, text: str, context: str = "", *, mode: Mode = CLEANUP) -> str`; all 4 `.clean()` call sites explicitly pass `mode=...`; every boundary validates `mode` via `validate_mode()` (`ADR-0014`).
    - 3-layer field-context/rules exclusion, warm `agy` profile-switch reset, per-thread Codex `baseInstructions`, plain scrollable responses (`diff=()` in narrow mode, `((SAME, answer),)` in Compare cells), and `SEC-004` (`ibus_engine.py` untouched) all hold end-to-end (`ADR-0015`).
    - Independent `radon cc` across all 15 Sprint 4 modules (206 blocks): every block grades ≤ B (avg A 3.17); `CleanupMode.finish` reduced from C-13 to **B (9)** via `_is_private`, `_skip_reason`, `_skip_session`, `_prepare_command`, `_drain_results`, and flat `_COPY[mode]`.
    - Zero unplanned dependencies, zero SDLC/build/mechanism edits (`pyproject.toml`, `Taskfile.yml`, `Makefile`, `mise.toml`, `docs/SDLC.md` untouched), zero edits to excluded boundary modules (`ibus_engine.py`, `dictation.py`, `diff_view.py`, `compare_pane.py`, `rules_file.py`, `names.py`, `transcript.py`, `sounds.py`, `acp_transport.py`, `main.py`).
  - Non-blocking notes for Stage 3 closeout:
    1. **Tank (Task C.1, `*devops sdlc-check`):** Update `docs/SDLC.md` §9 line 178 (`CleanupMode.finish` is now radon B (9), leaving only `Dictation.sync` at grade C) alongside `Last verified`.
    2. **Oracle (Task C.2, `*ora groom`):** Update `ADR-0014`/`ADR-0015` status in `docs/DECISIONS.md` from `Proposed` to `Accepted`, update `docs/PRD.md` `REQ-PROMPT-1` and `docs/sprints/ARCH_SPRINT4.md` draft headers to delivered/accepted, and optionally add `(in cleanup mode only)` to the pre-existing `Best (Jev)`/`First`/`Compare models` field-context sentences in `docs/USER_GUIDE.md` (lines 287, 299, 348) to echo lines 189–193/342–344/376–377.
    3. **Smith (Task C.3, `*user test`):** Spot-check multi-line prompt answers in **Output text** (line-1 scroll) and **Compare models** cells plus `"Copy answer"` recovery flow; all 3 Gate 2 HCI notes are implemented and real-GTK tested.
- Earlier reviews: Phase 1 APPROVED (`284 passed, 1 skipped`, `SEC-009` Fixed); Phase 2 APPROVED (`300 passed, 1 skipped`).
- Standing invariants: fail-loud settings/names (ADR-0013), SEC-004 never delete committed document text, ADR-0009 recipient policy, owner rejected watchdog fallback for release bug, never use `stash@{0}`.

## Current Task
**Status:** Sprint 4 Phase 3 / Final Code Review (`*lead review phase-3`, Task 3.6) APPROVED — handed off to Tank for Stage 3 closeout (`@Tank *devops sdlc-check`)
**Assigned to:** Morpheus
**Started:** 2026-12-08

### Progress
- [x] Authored `docs/sprints/ARCH_SPRINT4.md`, `ADR-0014`, and `ADR-0015` (passed Smith Gate 2 & Switch Gate 2b)
- [x] Reviewed root `task.md` against `PLAN` rubric (`SIZE=A GATE=S VERIF=S ALIGN=S OWNER=S LEVEL=A`)
- [x] Completed Task 1.5 Phase 1 Code Review (`*lead review phase-1`): APPROVED (`rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`)
- [x] Completed Task 2.5 Phase 2 Code Review (`*lead review phase-2`): APPROVED (`rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`)
- [x] Completed Task 3.6 Phase 3 / Final Sprint 4 Code Review (`*lead review phase-3`): APPROVED (`rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`), checked off Task 3.6 in `task.md`
- [x] Posted final coding phase approval and Stage 3 closeout handoff to `@Tank` in `agents/CHAT.md`

### Blockers
None

### Oracle Consultations
None this step.

## Next Steps
### Immediate Next Action
Participate in Sprint 4 Stage 3 closeout retrospective (Task C.4) when requested by Mouse/conductor.

### Waiting On
Tank (Task C.1 `*devops sdlc-check`), Oracle (Task C.2 `*ora groom`), Smith (Task C.3 `*user test`), Mouse (Task C.4 `*sprint retro`), Cypher (Task C.5 `*pm launch Sprint 4`)

### Planned Work
- [x] Task 1.5: Phase 1 code review (`*lead review phase-1`)
- [x] Task 2.5: Phase 2 code review (`*lead review phase-2`)
- [x] Task 3.6: Phase 3 / final Sprint 4 code review (`*lead review phase-3`)
- [ ] Task C.4: Contribute Morpheus domain retro note for Sprint 4
- [ ] Backlog (out of Sprint 4 scope): diff off GTK thread; `model_choice.py` silent Codex fallback (B1); non-atomic models-off write; broken `names.txt` symlink; superseded Best wait; stale verdict on model switch; log exception type in `model_race`; tests reading real `names.txt`; import `CleanupError` from `cleanup_error` everywhere

---
*Last updated: 2026-12-08*

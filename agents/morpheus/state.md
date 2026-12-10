# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-09 (`*lead review`, Settings shows server + models; uncommitted): one change required: remove dead `Fields.saved()` and its two calls (window closes on save, rebuilt on reopen). Everything else approved (model_names.py/fields.py boundaries, check-all-then-save, Jev per-request model confirmed against SDK signature). Red "not set up" message on first install accepted. After Neo: Smith, no re-review needed.
- 2026-12-09 (`*lead review phase-5`, Task 5.4): PASS (652 passed, 1 skipped). Trin's 3 fixes are root-cause (landed path never uses `_without`). Enable path reviewed, no code defect. With the flip Neo must: pin default-off tests to False (test_field_replace ~111/120 now assert True), update guide 'switched off' text and field_replace docstring. Owner try should include a long removal (150 ms wait unproven).
- 2026-12-09 (Phase 5 design, owner's try in an app with no preview): spoken `fix` words land in the box, so `replace_box` also removes them: BackSpaces = `len(removed) + len(tail)`, tail taken off the end of `target("")` only by exact suffix (`Source.tail`); `still()` and `at_cursor` fixed to match; refusal `no_preview` split into `no_words`/`mixed_words`/`no_engine`/`no_box_text`. EXPIRY 120 to 30 everywhere (ARCH_SPRINT5 s3-s5, s9b; ADR-0016; guide, stories, backlog). Owner asked for replacement on at 30 s: Owner Gate 2a, Switch judges adequacy (dialog wording lacked the miscount, near-match and spoken-words-removed sentences). Constant stays off. No source edited.
- 2026-12-08 (Phase 3 review, Task 3.4): code OK, no defects (italics; `disturbed()` precedes the BackSpaces; display skip correct). HELD: no Trin re-run PASS or Switch phase-3 gate recorded yet. Approval takes effect when both pass with no source change. `cleanup_mode.py` now 648 lines (fix-flow extraction still owed).
- 2026-12-08 (Phase 2 review, Task 2.6): APPROVED (489 passed, lint clean). Only `field_replace.py` forwards keys; `ENABLED = False`. SEC-013 = Task 2.7, with Phase 3. ARCH_SPRINT5 §4 now lists the selection refusal. Debt, non-blocking: `cleanup_mode.py` is 629 lines (488 at HEAD): extract the fix flow (`_prepare_fix`, `_show_fix`, `_show_correction`, `_pick_correction`). Closeout: `docs/SDLC.md` §9 must also list `FieldReplacer._refusal` as radon C (Tank).
- 2026-12-08 (Phase 1 review): APPROVED (423 passed, 1 skipped, lint clean). SEC-012 deferred to Task 2.1: in paste delivery it can only omit an exact copy of the just-spoken command, and nothing is removed. UAT issue 1 moved to Task 2.3; issue 2 accepted. Watch `cleanup_mode.py` size (extract the fix flow if it grows again).
- 2026-12-08 (plan review): Sprint 5 `task.md` APPROVED (PLAN rubric). Decided: typed text dies with the engine restore; separate remembered text (paste only, until Quit). Added Copy correction to Phase 1 (unfocused clipboard write may fail). ARCH_SPRINT5 + ADR-0016 updated (task 0.3 done).
- 2026-12-08 (redesign): owner rejected Ctrl+A; `fix` must work like `prompt`. New design: forwarded BackSpace + commit, engine held active 120 s after delivery, target = typed/reported text before cursor, outcomes UNTOUCHED/SENT/UNCERTAIN, off until owner accepts the two-sentence risk. Older Sprint 5 entries below are superseded. Cypher story list: ARCH_SPRINT5 section 9.
- 2026-12-08 (later): Sprint 5 arch + ADR-0016 revised: target is the whole entry box. Passive IBus report cannot prove completeness, so `read_box()` fails closed (expect paste-only on last output). Recommended, needs owner + Cypher story change: owner presses Ctrl+A then says `fix`; commit over selection (no delete call). `fix` words withheld from the box; shown only in Output text. `replace_box` keeps REPLACED/UNTOUCHED/UNCERTAIN, H1-H6 kept.
- 2026-12-08: Sprint 5 design gates passed (Smith 2, Switch 2b). Amended ARCH_SPRINT5 + ADR-0016: `done(Outcome)` = REPLACED/UNTOUCHED/UNCERTAIN (SEC-011, Open until verified), H1-H6 folded in. Open: Cypher rewords 17.1/17.3/17.6 if all-or-nothing is confirmed.
- 2026-12-08: Sprint 5 (`fix` command) architecture written: `docs/sprints/ARCH_SPRINT5.md`, ADR-0016 (Proposed). One `replace_previous(token, previous, corrected, done)` method, off until NDOCK-15 passes and owner accepts; `FIX` mode passes previous output as `context`. Risks: GNOME Shell relays all Wayland apps as one client (no per-app allow list); unfocused clipboard set likely fails (spike tests first). Spike envs: mocks, private ibus-daemon + GTK IM module, nested headless gnome-shell. No new build tooling.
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
**Status:** Settings server/models review done: one removal sent to Neo, then Smith
**Assigned to:** Morpheus
**Started:** 2026-12-09

### Blockers
None for this review.

## Next Steps
### Immediate Next Action
Neo removes `Fields.saved()` and runs `make test` + `make lint`; then Smith.

### Waiting On
Neo.

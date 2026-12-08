# Neo state

## Context
- **Recent decisions:**
  - Sprint 4 Phases 1 & 2 passed all gates (`Trin`, `Switch`, `Morpheus`).
  - Sprint 4 Phase 3 completes prompt-command session orchestration (`nerd_dock/cleanup_mode.py`), GTK UI/app updates (`nerd_dock/transcript_view.py`, `nerd_dock/window.py`, `nerd_dock/app.py`), and user documentation (`docs/USER_GUIDE.md`).
  - Aligned `CleanupMode._launch` to pass identical `(session.input_text, context, mode=session.mode)` (with `context=""` in prompt mode) to both `comparison.start()` and `cleaner.clean()` so `FirstCleaner`/`BestCleaner` `(text, mode)` candidate caches hit with zero duplicate model calls.
  - Refactored `CleanupMode.finish` via `_is_private`, `_skip_reason`, `_skip_session`, `_prepare_command`, and flat `_COPY[mode]` mapping, dropping `CleanupMode.finish` from radon C to `B (9)` (all modified modules ≤ B).
  - Closed remaining `SEC-010` items: #4 (sticky `token.sensitive` + live `private_field` guard in `drain()` and `_skip_reason()`, `transcript.clear()` on sensitive skip, and `_drain_results()` + `mode` reset in `shutdown()`) and #7 (`USER_GUIDE.md` terminal multi-line newline risk and `agy` temporary namespace crash residue for prompt passages).
  - Applied all 3 Smith Gate 2 notes: #1 guarded `TranscriptView.show_text` append with `bool(self._shown) and text.startswith(self._shown)` and reset `vadjustment` to `get_lower()` on full replacement so line 1 and top margin appear at `0.0`; #2 skipped `"No edits needed."` in both `_accept()` and `_keep_aside()` in prompt mode; #3 updated `_cleanup_row` subtitle while keeping `test_settings_and_quit_fit_default_window_without_scrolling` green on 420×840 GTK, and explicitly explained in `docs/USER_GUIDE.md` why focused-field text is excluded in prompt mode.
- **Key findings:** On real GTK 4, `Gtk.TextView.scroll_mark_onscreen(start_mark)` after scrolling down stopped at `vadjustment=14.0` (the top of line 1 below `top_margin=8`); resetting `vadj.set_value(vadj.get_lower())` before `scroll_mark_onscreen` brings line 1 and its top margin cleanly to `0.0`. Keeping `mode=%s` after `reason=%s` in `cleanup_mode` log lines preserved existing `"phase=recovery reason=focus_out"` diagnostics tests while tagging every log line with metadata-only `mode=%s`.
- **Important notes:** Owner rules: strict TDD (failing unit test first, verify red, smallest clean green); run builds through `bobp make <target>`; no manual/live/screenshot testing unless asked; never touch `stash@{0}` or `~/.config/nerd-dock/`; commit and push only when explicitly asked.

## Current Task
- **Status:** Phase 3 complete — handed off to Trin (`*qa uat phase-3`)
- **Assigned to:** Neo
- **Started:** 2026-12-08
- **Description:** Sprint 4 Phase 3 (`*swe impl phase-3`, Tasks 3.1, 3.2, and 3.3).
- **Progress:** Tasks 3.1–3.3 checked off in `task.md`; 325 passed, 1 skipped (89% cov), including real GTK layout fit, prompt UI/recovery, and scroll-to-line-1 tests; `bobp make lint` 10.00/10 clean (`CleanupMode.finish` radon `B (9)`, all Phase 3 modules ≤ B).
- **Blockers:** None
- **Consultations:** Satisfied Smith Gate 2 Notes #1–#3, Switch `SEC-010` #4 & #7, and Morpheus Phase 2 review notes.

## Next Steps
- **Immediate next action:** Wait for Trin (`*qa uat phase-3`), Switch (`*sec review phase-3`), and Morpheus (`*lead review phase-3`) gates.
- **Waiting on:** Phase 3 gate reviews and Stage 3 Sprint 4 closeout.
- **Planned work:** Address any Phase 3 review feedback if raised; do not commit/push unless explicitly asked by owner.

---
*Last updated: 2026-12-08*

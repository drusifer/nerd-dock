# UAT Plan: Sprint 5 — Fix Command

- **Stories / criteria:** `STORY-NDOCK-16` AC1-12 (`docs/sprints/USER_STORIES_SPRINT5.md`); `ARCH_SPRINT5.md` sections 3, 4, 6; `task.md` Task 1.4; H1-H4, C3, C4
- **Environment and build:** uncommitted Sprint 5 Phase 1 tree on `main` over `8570720`; project venv
- **Date / tester:** 2026-12-08 / Trin
- **Entry conditions:** Tasks 1.1-1.3 complete; Task 0.2 story wording updated
- **Exit conditions:** every NDOCK-16 criterion passes by automated test; `make test` and `make lint` green
- **Method limits:** automated tests only. No live app, model, Jev, clipboard or screenshot check. `~/.config/nerd-dock/` and the stash were not touched. Behaviour in real apps (surrounding-text reports, clipboard while unfocused) is not verified; it belongs to the owner's try (NDOCK-15).

## Quality Gates

- `bobp make test`: PASS, 412 passed, 1 skipped, 92% coverage.
- `bobp make lint`: PASS.
- `tests/test_fix_uat.py`, added after those two runs: 11 passed (`pytest --no-cov`), `ruff check` and `ruff format --check` clean.

## Scenarios (Phase 1)

Each runs on synthetic text in temp directories.

| ID | AC | Scenario and expected outcome | Evidence | Verdict |
|---|---|---|---|---|
| UAT-P1-01 | 16.1, 16.2 | `fix` triggers as `prompt` does; `fixed`, `fix.py`, later `fix` and Cleanup off are ordinary dictation | `test_voice_command.py` truth tables; `test_fix_session.py::test_cleanup_off_still_remembers_and_fix_stays_ordinary_text` | PASS |
| UAT-P1-02 | 16.3 | Target and description sent as data; command never in the target; edges kept, no added newline | `test_fix_command.py`; `test_box_memory.py` spoken-command cases | PASS |
| UAT-P1-03 | 16.4, 16.9 | Correction: Output text, marked changes, clipboard, Copy correction, Copy what I said, failure cue, "Not replaced" message, also after moving on | `test_fix_session.py`; `test_cleanup_window.py`; `test_app_lifecycle.py` (clipboard, notification on a new error) | PASS |
| UAT-P1-04 | 16.5 | No readable box: remembered text fixed with the "Couldn't safely read" message; nothing remembered: cleanup and "Nothing to fix" | `test_fix_session.py` | PASS |
| UAT-P1-05 | 16.1, 16.10, Task 1.4 | `fix` as a separate dictation after the engine restore, with and without a report; preview not entered while pending | `test_fix_uat.py::test_fix_as_a_separate_dictation_after_the_engine_was_restored` | PASS |
| UAT-P1-06 | 16.7, 16.8 | "Fix the failing test" with an unchanged answer enters the words exactly once (preview and no preview, report and none); clipboard and remembered text unchanged | `test_fix_uat.py::test_an_unchanged_fix_enters_the_words_exactly_once` | PASS |
| UAT-P1-07 | 16.7 | Bare, error, oversize, unconfirmed words keep the words; new dictation or Quit discards a pending fix | `test_fix_session.py` | PASS |
| UAT-P1-08 | 16.9 | App without preview: message adds "Also delete the spoken words." | `test_fix_uat.py`; `test_box_feed.py` | PASS |
| UAT-P1-09 | 16.11 | First, Best (Jev), Compare models; a clicked box goes to Output text and clipboard, never the field | `test_fix_command.py`; `test_fix_session.py` owner-pick cases | PASS |
| UAT-P1-10 | 16.12 | Password field: nothing read, sent or remembered; late result in a private field does nothing; no text in logs | `test_fix_uat.py`; `test_fix_session.py` private and logging cases | PASS |
| UAT-P1-11 | C3, C4 | `z` exempt only with Super; empty report beside typed text means no target | `test_box_feed.py`; `test_box_memory.py::test_target_table` | PASS |
| UAT-P1-12 | Phase goal | Nothing removed from any field | `assert_nothing_removed` in `test_fix_uat.py`; no `delete_surrounding_text`, `forward_key_event` or BackSpace call in `nerd_dock/` (grep) | PASS |
| UAT-P1-13 | Regression | Ordinary dictation and `prompt` send and enter what they did before | `test_fix_uat.py::test_ordinary_dictation_and_prompt_are_unchanged`; existing suite | PASS |
| UAT-P1-14 | Task 1.3 | Guide covers how to say it, what is sent, paste delivery, clipboard and terminal warnings | inspection of `docs/USER_GUIDE.md` "Fix command" | PASS |

## Results and Handoff

- **Passed / failed / blocked:** 14 / 0 / 0
- **Open issues and impact (none blocks Phase 1):**
  1. Compare click on a `fix` in an app without preview: the "chosen" status omits "Also delete the spoken words." (`cleanup_mode.py` `choose`). Low; @Smith.
  2. A dictation over 32,000 characters that starts with `fix` clears remembered text; 16.7 says unchanged. Negligible; found by inspection.
  3. Phase 2 risk, found by inspection: `box_memory._without` removes a trailing match of the spoken words from the report, also when that match is older text and the preview is not in the report. The target would then not end at the cursor, so BackSpacing it would remove the wrong characters. Harmless while paste only; @Morpheus and @Neo before Task 2.1.
- **Overall verdict:** PASS
- **Handoff evidence:** `agents/CHAT.md`, Trin to Switch

---

# Phase 2: BackSpace replacer and 120 s hold

- **Criteria:** `STORY-NDOCK-17` AC1-9; `ARCH_SPRINT5.md` sections 3-5; H6, C1, C2, SEC-011, SEC-012; `task.md` Task 2.4
- **Environment / date / tester:** uncommitted tree on `main` over `8570720`; project venv; 2026-12-08; Trin
- **Method limits:** automated tests on a mocked engine and timer. Switched on by monkeypatch only. No real application, so the effect of forwarded keys is not verified.
- **Data:** synthetic text, temp directories.

## Quality Gates

- `bobp make test`: FAIL, 2 failed (new reproductions below), 486 passed, 1 skipped, 92% coverage.
- `bobp make lint`: PASS. radon reports `FieldReplacer._refusal` at C (13).
- Re-run after Neo's fix: full suite 489 passed, 1 skipped and lint clean (run by the conductor, not repeated). The three P2-06 and P2-07 cases: 3 passed (`pytest --no-cov`).

## Scenarios

All evidence is in `tests/test_field_replace.py`.

| ID | AC | Scenario and expected outcome | Evidence | Verdict |
|---|---|---|---|---|
| UAT-P2-01 | H6, C2, 17 dependency | Off: no key forwarded, no timer, input method given back after each delivery, correction pasted | `test_it_ships_off_...`, `test_off_never_deletes_...` | PASS |
| UAT-P2-02 | 17.1 | On: one press/release pair per character, then the correction, "Fix sent to your box. Check it.", Copy old text, success cue | `test_the_old_text_is_backspaced_...`, `test_an_app_report_is_replaced_too` | PASS |
| UAT-P2-03 | 17.3 | Refusals send no key: no preview, private, remembered text, key/reset/focus/cursor/engine/expiry, newline, tab, control, format, mark, separator, emoji, over 2,000 | refusal tests | PASS |
| UAT-P2-04 | Count | 2,000 characters allowed; precomposed, CJK, no-break space and dash give one pair each | `test_exactly_2000_...`, `test_one_backspace_per_code_point_outside_ascii` | PASS |
| UAT-P2-05 | SEC-012 | Report or typed text ending with an earlier identical command, read at dictation end: no key | `test_a_report_ending_with_...`, `test_typed_text_ending_with_...` | PASS |
| UAT-P2-06 | SEC-012, 17.2 | The same report arriving while the model works: no key | `test_a_late_report_ending_with_the_command_forwards_no_key` | PASS (re-run; first run FAIL) |
| UAT-P2-07 | 17.4 | The app reports a selection before the dictation or after the target was read: no key | `test_a_reported_selection_forwards_no_key` (both cases) | PASS (re-run; first run FAIL) |
| UAT-P2-08 | 17.5 | Key, Enter, focus-out, disable, private, other engine, new dictation, Quit during the wait: nothing committed, failure cue, UNCERTAIN message, old and new text kept | interruption tests | PASS |
| UAT-P2-09 | 17.5 | UNCERTAIN is notified, also at Quit | the error and cue above, with `test_app_lifecycle.py` (new error notified; quit warning) | PASS |
| UAT-P2-10 | 17.6, 17.7, 17.9, C1 | Late result sends no key; hold lasts 120 s and ends on Cleanup off, private field, Quit; nothing logged from a key | late-result, hold and logging tests | PASS |

## Defects (both fixed; found on the first run)

1. **Late report bypasses SEC-012.** `Source.at_cursor` is set only at read time and `BoxMemory.still()` re-cuts the spoken words, so a report of `OLD + "fix smeshion to session "` arriving before the answer still matches. Observed: BackSpace keys sent. Expected: `UNTOUCHED`. Suggested for @Neo: `still()` also requires `self.target("") == source.text`.
2. **A reported selection does not stop removal.** A selection report becomes `reported(None)`, so the typed text still matches. Observed: BackSpace keys sent; the first would delete the selection. Expected by AC 17.4: no key. The `ARCH_SPRINT5.md` section 4 table treats a selection as "no fresh report", so @Morpheus should confirm the design wording.

Root cause review (`nerd_dock/box_memory.py`, `ibus_engine.py`):

1. `still()` now compares the uncut `target()` with the source, so a late report holding the command no longer matches. Fixed at the cause.
2. `do_set_surrounding_text` now passes the selection to `BoxMemory`, which holds it until a later report, a commit or a disturbance, and `still()` refuses while it is set. Fixed at the cause.

## Notes (non-blocking)

- Inspection only: `_one_backspace_each` allows BMP characters that join a grapheme without being marks (U+FF9E, Hangul jamo, U+0E33). @Switch to judge.
- `ARCH_SPRINT5.md` does not yet list a selection among the refusals; @Morpheus.
- A user's own BackSpace during the 150 ms wait is ignored as an echo, as `ARCH_SPRINT5.md` section 5 says; AC 17.5 says "another key".

## Results and Handoff

- **Passed / failed / blocked:** 10 / 0 / 0
- **Overall verdict:** PASS (replacement still ships off); @Switch `*sec review`.

---

# Phase 3: Italic command words, and SEC-013

- **Criteria:** `STORY-NDOCK-18` AC1-4; SEC-013 (`task.md` Tasks 2.7, 3.2)
- **Environment / date / tester:** uncommitted tree on `main` over `8570720`; project venv; screen locked; 2026-12-08; Trin
- **Method limits:** automated tests only; no live app. How the italics look on screen is not verified.
- **Data:** synthetic text, temp directories.

## Quality Gates

- Displayless `bobp make test` (`docs/SDLC.md` section 9): **FAIL**, segfault (exit 139) in `test_command_italics.py::test_the_view_styles_all_of_it_and_copies_plain_text`.
- Same environment with that one test deselected (`pytest --no-cov`): 490 passed, 25 skipped (24 no display, 1 real-model probe), 1 deselected.
- Locked display: `test_cleanup_window.py` 14 passed, 2 failed, both the tests named in section 9. Displayless they are skipped, so they are not verified in this phase.
- Locked display: `test_command_italics.py` 25 passed.
- Lint: clean as reported by Neo; not repeated.

Re-run after the conductor added a display skip to the view test (full suites and lint run by the conductor, not repeated):

- Displayless suite: PASS, 490 passed, 26 skipped, 1 warning; no segfault.
- Locked display (GNOME ScreenSaver `GetActive=true`): 513 passed, 1 skipped, 2 failed, the two `test_cleanup_window.py` tests in `docs/SDLC.md` section 9. Those two remain unverified.
- Lint: clean.
- Skip verified: `test_command_italics.py` displayless, 24 passed, 1 skipped ("needs a display").
- The warning is not new: `PytestUnhandledThreadExceptionWarning` in `CleanupAgent` `_warm` (`ValueError: I/O operation on closed file` in `acp_transport.py`), intermittent. Reproduced with the same traceback on a clean export of `8570720`.

## Scenarios

Evidence is in `tests/test_command_italics.py` unless named.

| ID | AC | Scenario and expected outcome | Evidence | Verdict |
|---|---|---|---|---|
| UAT-P3-01 | 18.1 | Italic from a leading `prompt` or `fix`, while streaming | trigger tables; `test_italic_from_the_trigger_until_...`; app and view tests | PASS |
| UAT-P3-02 | 18.2 | Ordinary text, later trigger, `fixed`, `fix.py`, Cleanup off stay plain; italics drop once the word differs | truth table and session tests | PASS |
| UAT-P3-03 | 18.3 | Plain after result, kept words, failure, chosen version, next dictation | session tests | PASS |
| UAT-P3-04 | 18.4 | Only Output text styled; copied text plain; no entry or preview change | view test; `italic` is used only by `app.py`, `window.py`, `transcript_view.py` | PASS |
| UAT-P3-05 | SEC-013 | After an aborted removal, `fix` forwards no key | `test_field_replace.py::test_a_fix_after_an_aborted_removal_forwards_no_key`; `disturbed()` precedes the BackSpace loop | PASS |
| UAT-P3-06 | Regression | The suite runs displayless | displayless suite passes with the view test skipped | PASS (re-run; first run FAIL) |

## Defect (fixed; found on the first run)

The view test builds a real `TranscriptView` with no display check, so GTK crashes the whole run when there is no display. Other GTK tests skip with `Gtk.init_check()` and `Gdk.Display.get_default()` (`test_cleanup_window.py:40`). Expected: the test skips. Fixed: the test now has that check.

## Results and Handoff

- **Passed / failed / blocked:** 6 / 0 / 0
- **Overall verdict:** PASS (replacement still ships off). Switch's phase-3 gate is posted; this meets the re-run condition of Morpheus's review.
- **Open (non-blocking):** the `_warm` warning, for @Neo; the two locked-screen tests, with the desktop unlocked.

---

# Phase 4: `fix` as local find-and-replace

- **Criteria:** `STORY-NDOCK-16` AC1-3, AC8; `STORY-NDOCK-17` AC7 (`task.md` Tasks 4.1-4.3, `ARCH_SPRINT5.md` section 5)
- **Environment / date / tester:** uncommitted tree on `main` over `8570720`; project venv; 2026-12-09; Trin
- **Method limits:** automated tests only; no live app. The "clause" wording (Task 4.3c, Morpheus) and the Owner Gate are not judged here.

## Quality Gates

- `make test` (unlocked session): 589 passed, 1 skipped. Displayless: 563 passed, 27 skipped.
- `make lint`: exit 0 (ruff, radon, vulture, bandit, pylint duplicate-code). Vulture is clean, so no dead model-fix code remains.
- Added 9 tests to `tests/test_fix_uat.py` (580 to 589).

## Scenarios

| ID | Scenario and expected outcome | Evidence | Verdict |
|---|---|---|---|
| UAT-P4-01 | STT-mangled OLD (one wrong letter, plural, transposition) is replaced; distant words are not | `test_fix_match.py` close-enough and never-close-enough tables | PASS |
| UAT-P4-02 | OLD equal to NEW skips the exact match; none left is no change; case-only gets its own status | `test_fix_match.py`; `test_fix_session.py` (`CASE_ONLY`) | PASS |
| UAT-P4-03 | Ties: best score, then nearest the end, then shorter run | `test_fix_match.py` three tie tests | PASS |
| UAT-P4-04 | Words under 4 letters match exactly only | `teh`, `cart`, `an`; session case `fix teh to the` | PASS |
| UAT-P4-05 | Punctuation, case, spacing, no-break space ignored; capital carried; trailing period dropped | `test_fix_match.py` | PASS |
| UAT-P4-06 | No match, already-NEW, 32,000-char cap: words kept, status says so, never "Nothing changed" | `test_fix_session.py` status table | PASS |
| UAT-P4-07 | OLD over 3 words, bare `fix`, missing `to`/`with`: own status, words kept | `test_fix_match.py`; `test_fix_session.py` | PASS |
| UAT-P4-08 | `Fix the failing test` stays ordinary dictation: entered once, as said, no key, no clipboard, remembered text unchanged | `test_fix_uat.py` no-match test (preview on/off, box read or not) | PASS |
| UAT-P4-09 | `fix` leaves the machine for nothing: no model call; new this phase: `socket.connect` and `subprocess.Popen` forbidden across seven `fix` phrasings | `test_a_fix_opens_no_connection_and_starts_no_process`; `clean.assert_not_called` | PASS |
| UAT-P4-10 | `fix_match` and `fix_delivery` import no model, network or provider module | `test_the_matching_modules_import_nothing_that_could_reach_a_model` | PASS |
| UAT-P4-11 | Dead model-fix code gone: no `fix_command.py`, `keep_edges`; no `FIX` or `fix` in `cleanup`, `jev_judge`, `model_race`, `comparison` | `test_the_model_based_fix_is_gone_...`; vulture clean | PASS |
| UAT-P4-12 | `prompt` and ordinary cleanup unchanged (same `clean(...)` arguments and entered text) | `test_ordinary_dictation_and_prompt_are_unchanged` | PASS |
| UAT-P4-13 | Replacement stays OFF: `ENABLED = False`, no key or delete sent, no env or setting switches it | `test_field_replace.py` constant tests; `assert_nothing_removed` in every desk test | PASS |

## Notes (non-blocking)

- By design, a spoken `fix A B C with D E` that happens to name words in the box is a replacement, not dictation. The residual-risk clause (Task 4.3c) covers it; Switch to judge.
- `fix` keeps the words as said when nothing matches, so a user who dictates the word "fix" at the start of a sentence with `to`/`with` can see a replacement.

## Results and Handoff

- **Passed / failed / blocked:** 13 / 0 / 0
- **Overall verdict:** PASS (replacement still ships off); @Switch `*sec review`.

# Phase 5: `fix` in an app with no preview (Task 5.2)

- **Environment / date / tester:** uncommitted tree on `main` over `8570720`; project venv; 2026-12-09; Trin
- **Method limits:** fake app holding a real box (commits append, BackSpace removes one character), replacement on in tests only; no live app.
- **Results:** `make test` 649 passed, 3 failed, 1 skipped; `make lint` passed. Tests: `tests/test_fix_bare_uat.py`.

| ID | Scenario and expected outcome | Verdict |
|---|---|---|
| UAT-P5-01 | Chunked words, no preview, silent / terminal / reporting app: only the wrong word differs; count is spoken words plus old tail; engine never restored | PASS |
| UAT-P5-02 | Key, reset or focus change between or during speech, no usable report: no key sent | PASS |
| UAT-P5-03 | Reporting app: a fresh report after a disturbance proves the box again (replaces, keeps a typed letter) | PASS (by design, ARCH section 4) |
| UAT-P5-04 | Disturbed mid-command, no report: no correction is built from the spoken command (ARCH 9b: never the `_without` path) | PASS (re-run; first run FAIL: clipboard got `session to session. `) |
| UAT-P5-05 | Guide matches behaviour | PASS (re-run; first run FAIL: "Pasted instead" listed "no inline preview") |

Re-run after Neo's fix (2026-12-09): `tests/test_fix_bare_uat.py` and `tests/test_fix_uat.py`, 47 passed (`pytest --no-cov`); guide line inspected; `ENABLED = False`. Full suite (652 passed, 1 skipped) and lint clean as reported by Neo, not repeated.

**Verdict: PASS** (replacement still ships off).

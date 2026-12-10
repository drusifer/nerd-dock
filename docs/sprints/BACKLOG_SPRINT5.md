# Backlog carried out of Sprint 5

> 2026-12-09: Nerd-Dock is now SaySo (ADR-0017). In open items, read `nerd_dock/` as `sayso/` and `~/.config/nerd-dock` as `~/.config/sayso`.

Maintained 2026-12-08, updated 2026-12-09 (Phase 4 amendment) by Cypher from `docs/sprints/RETRO_SPRINT5.md`, the Sprint 5 gate records
and `docs/sprints/BACKLOG_SPRINT4.md`. Nothing here is scheduled or committed to a sprint; Mouse
moves selected items to `task.md` at sprint planning.

---

## Sprint 5 launch record

**Sprint 5 (Fix command) is launch-ready, source-complete only, after the Phase 4 amendment
(2026-12-09).** No version bump (`pyproject.toml` stays `0.5.0`), install, commit or push; no
`CHANGELOG.md` exists and none was created.

- **Delivered:** `STORY-NDOCK-16`: `fix OLD to NEW` (or `with`) is a local find and replace
  (`nerd_dock/fix_match.py`), with no model, delivered by paste. `STORY-NDOCK-18`: italic command
  words. `STORY-NDOCK-17` (replacement) is built, now as a tail edit back to the match start, and
  **off** (`field_replace.ENABLED = False`); the owner has not accepted the risk.
  `STORY-NDOCK-15` (owner try) has **not** been run.
- **Evidence:** Trin UAT Phase 4 13/0 PASS (`docs/sprints/UAT_PLAN_SPRINT5.md`; not posted to
  `agents/CHAT.md`); Switch phase 4 gate, no blocking findings; Tank re-close `sdlc-check`
  conforms (589 passed, 1 skipped; displayless 563/27; lint and secret scan clean); Smith
  re-acceptance APPROVE (evidence only).
- **Verdicts:** Morpheus's Phase 4 review (PASS), Trin's UAT (PASS 13/0) and Oracle's groom were reported to the conductor and recorded in `agents/CHAT.md` by Bob's note; the authors did not post them themselves.
- **Limits:** nothing was tried in a live app. The model-based `fix` (Compare, First, Best,
  Gemini) is gone; its backlog items are retired (see B54).

---

## Prioritized Order

| Rank | Priority | Items | Why |
|---|---|---|---|
| 1 | P0, owner-gated | **B52** Enable automatic replacement | The owner asked for `fix` to correct the box itself; today it only pastes |
| 2 | P0 | **B53** | Nothing about `fix` has been seen in a real app |
| 3 | P0 | **B45**, **B1** | Bluetooth mic unusable; a bad saved choice silently picks another provider |
| 4 | P1 | **B39**, **B38**, **B54** | Who receives text, what failed, and what the recovery button and `fix` wording say |
| 5 | P1 | **B18**, **B19**, **B46**, **B16**, **B6** | Supply chain, open mic, dictation reliability |
| 6 | P2 | **B50**, **B26**, **B49**, **B58** | Test determinism |
| 7 | P2 | **B47**, **B48**, **B7**, **B2**, **B3**, **B11**, **B44** | Prompt and multi-model polish |
| 8 | P2 | **B55**, **B56**, **B57**, **B59**, **B35**, **B31**, **B32**, **B25** | Structure, records and docs |
| 9 | P3 | All other items below | Rank at sprint planning |

---

## B52: Enable automatic replacement (top item)

**Gate: the owner's recorded risk acceptance.** Asking for the feature is not acceptance. Without
it the constant stays off. The statement to accept or decline:

> Nerd-Dock deletes by pressing BackSpace without being able to see your box for certain, so if something changed it unnoticed (mainly a mouse click, selection or paste, or the app rewriting it), it can delete text you did not mean to change. An app may also count or order those keys differently than expected and leave the text partly deleted or garbled; **Copy old text** is the only recovery Nerd-Dock offers. For 30 seconds after dictating, Nerd-Dock also receives every key you press, without logging or storing any. Because `fix` is a find and replace, a wrong near match can silently change words you did not mean to change; **Copy old text** is the recovery.

In order:

1. Owner accepts or declines (*Owner*).
2. Re-review. Includes Trin's open note that some characters which join a grapheme (U+FF9E, Hangul
   jamo, U+0E33) are not refused. Switch judged it Low (Phase 4): add conjoining Hangul jamo to
   the refused set before replacement is enabled (*Switch*, *Neo*). The tail edit narrows what is
   removed (back to the match start) but not the exposure.
3. Settle the wording gap: `STORY-NDOCK-17` AC5 says another key aborts, but the owner's own
   BackSpace during the 150 ms wait is ignored (*Cypher, Morpheus*).
4. If accepted, record it, dated and expiring within 90 days, in
   `agents/switch/accepted-risks.json` (*Switch*), then turn the constant on (*Neo*).
5. Owner runs the `STORY-NDOCK-15` try with disposable text. Any wrong removal turns it off.
6. Mark ADR-0016 Accepted only after that (*Oracle*).

---

## New Items from Sprint 5

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B53 | Live try of what is delivered now: `fix OLD to NEW` by paste in T3 Code, browser and terminal, how often the close match picks the wrong words from real speech recognition, whether the clipboard write works while Nerd-Dock is unfocused, what apps report as box text, and how the italics look | Retro, Trin | Owner |
| B54 | Smith's two Phase 4 notes. (1) `docs/USER_GUIDE.md` names **Copy old text** as the recovery in the paste-only risk text, but that button appears only after keys are sent, which never happens while replacement is off; say what to use now (**Copy correction**, or undo in the app). (2) The status "Not replaced." may read as a failure when paste delivery is the normal result with replacement off; reword | Smith | Oracle, Neo |
| B55 | Split the `fix` flow out of `nerd_dock/cleanup_mode.py` (648 lines) | Morpheus | Neo |
| B56 | Records: SEC-012 and SEC-013 have no finding files; Oracle's groom posted no rubric verdicts (Tasks C.2, R.2); Trin's Phase 4 UAT and Morpheus's Phase 4 review verdicts are not in `agents/CHAT.md`; `task.md` checkboxes lag the posted verdicts | Retro, Cypher | Switch, Oracle, Trin, Morpheus, Mouse |
| B57 | Add `REQ-FIX-1` to `docs/PRD.md` (can be done with B35) | Cypher | Cypher |
| B58 | Intermittent `PytestUnhandledThreadExceptionWarning` in `CleanupAgent` `_warm` (`acp_transport.py`); also reproduces on `8570720` | Trin | Neo |
| B59 | Neo's deviation in `fix_match.py`: `OLD == NEW` also skips runs that already hold the exact words (otherwise `fix github to GitHub` replaces words in `use github`). Confirmed by Morpheus; recorded in ARCH_SPRINT5 §5 (resolved) | Neo | Morpheus |

**Updates to older items:** B50's two locked-screen tests stayed unverified in Sprint 5. B51 also
covers `FieldReplacer._refusal` (radon C). B27's `main.py` wiring gap is partly covered by
`tests/test_main.py`.

**Retired by the Phase 4 amendment (no model in `fix`):** the Sprint 5 note that a Compare pick on
a remembered-text `fix` drops "check before pasting"; that some Gemini errors say "Cleanup" during
`fix`; and that the guide's First/Jev status line is not shown for `fix`. `fix` has no Compare
boxes, no pick, no provider errors and no First or Jev line. Smith confirmed all three moot.

**Ways of working (retro):** ask the owner which text is the target, which apps matter and whether
an extra key is acceptable before designing (*Cypher, Morpheus*); give new view tests the display
skip guard (*Neo*).

---

## Carried-Forward Items from Sprint 4

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B47 | `docs/USER_GUIDE.md` Sounds table (line 116): extend `"Cleanup improved the text"` to also note that inserting a prompt answer plays `audio-volume-change` | U, O | Oracle |
| B48 | `nerd_dock/compare_pane.py`: tailor copy (`Copy <name>'s text`) and locked-model (`<name> is the chosen cleanup model`) tooltips when displaying prompt answers so wording matches prompt mode | U | Neo |
| B49 | Add unit test covering `nerd_dock/model_race.py:117` (defensive `MAX_INPUT_CHARS` length guard, currently the sole uncovered line in `model_race.py`) | T, N | Trin / Neo |
| B50 | Stabilize locked-screen frame-clock GTK tests in `tests/test_cleanup_window.py` (`test_real_cleanup_action_persists_and_is_independent` and `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`) so active GNOME ScreenSaver does not stall them (e.g., `gtk-enable-animations=False` or deterministic pumping) | D, N | Neo / Trin |
| B51 | Reduce `Dictation.sync` complexity below radon grade C (currently C(14), the sole remaining grade-C function after `CleanupMode.finish` was reduced to B(9) in Sprint 4) | M, D | Neo |

---

## Carried-Forward Items from Sprint 3 and Earlier

### High priority

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B1 | `model_choice.py:17-20`: an unreadable saved choice silently uses Codex, so dictation or prompts can go to a provider the owner did not choose. An unknown saved name does the same, and a failed save is only logged. Breaks the fail-loud rule (ADR-0009, ADR-0013) | M, T, N; failed save: O | Neo |
| B45 | **Bluetooth mic is unusable** (Pixel Buds Pro 2, Intel AX211). Super+Z switches the buds to headset mode and back, and the voice link fails: dropped or silent recordings, buds disconnecting, words clipped for about 1 s at the start. Reproduced with `parec` alone, so below Nerd-Dock: failed 1 of 5 (default LC3-SWB), 2 of 10 (mSBC), 3 of 10 (held in headset mode). Logs: `spa.bluez5: Failure in Bluetooth audio transport`, `hci0: corrupted SCO packet`. Untried: 5 GHz Wi-Fi (was 2.4 GHz), buds multipoint off, recording from a non-Bluetooth mic while the buds only play | Owner; 2026-12-07 | Neo, Tank |

### Defects and robustness

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B2 | D5: the verdict is read from the model selected when the result is applied, so changing model mid-cleanup can attach an earlier run's verdict | T, M | Neo |
| B3 | D6: the recovery path (copy only) never shows the Best or First verdict | T | Neo |
| B4 | First diff of each comparison box still runs on the GTK thread, and Best recomputes all once when scores arrive (about 430 ms at 4,133 characters; 3 s per pass at 6,000 synthetic) — cleanup mode | M, T | Neo |
| B6 | A superseded Best run still blocks the next passage's cleanup, up to 40 s | M | Neo |
| B7 | A checked model that is not set up is silently dropped; its box says "Not run." with no reason. Needs the owner's decision on how loud to be | M | Cypher, Neo |
| B8 | `model_race.py` turns an unexpected exception into "Failed." without logging its type | M | Neo |
| B9 | The `models-off` write is not atomic | M, T | Neo |
| B10 | A dangling `names.txt` symlink counts as no file | M, T | Neo |
| B11 | The unreadable-switches message says "no model is checked", but a single chosen model stays checked and runs | T | Neo |
| B13 | `window.py` Cleanup subtitle (`"Correct grammar after stopping, or start with 'prompt'."`) still phrases cleanup narrowly as "Correct grammar" rather than full cleanup edits | M | Neo |
| B14 | After stopping a stuck hold with the window's Stop button, the portal still counts the key as held, so the next press may be ignored. Code reading only, not tried | O | Trin to check |
| B15 | `make install` while a hold-mode app runs gives Super+Z back to GNOME until the app restarts | N | Neo |
| B16 | A key released before the server connects: captured audio is not sent | N | Neo |
| B17 | Start at login has not been verified after a real re-login | N | Trin |
| B46 | "Cleanup skipped: final words were not confirmed" shown although all words arrived, with Nerd-Dock itself focused. Cause not found. Related: a tap released before the server connects also shows it (see B16) | Owner; 2026-12-07 | Neo |

### Security

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B18 | `SEC-007`: Python dependencies unlocked and unaudited; add a lockfile and `security-scan-python`, record in SDLC (mechanism change); consider `typesafe-sdk<0.8` | S, D | Switch, Tank |
| B19 | `SEC-008`: mic can stay on if Super comes up first with no text field focused. Limitation is in `USER_GUIDE.md`; decide whether more is wanted. Manual release-order check outside a text field and with a quick tap | S | Smith, Trin |
| B20 | Model output may contain newlines (`DEL` and `C1` controls are now rejected via `SEC-010` #1, and multi-line prompt answers in a terminal are disclosed via `SEC-010` #7); evaluate whether spoken-punctuation newlines in cleanup mode warrant any further terminal safeguard | S | Switch, Neo |
| B21 | `model-on` accepts any model name over D-Bus | S | Neo |
| B22 | `~/.config/nerd-dock/names.txt` is mode 644; 600 suits personal names | S | Owner |
| B23 | `.githooks/pre-commit` uses the older `gitleaks protect --staged` form (works with 8.30.1) | S | Tank |
| B24 | Provider-side retention and data terms (including Tinker and TypeSafe) were outside the review | N, S | Switch |
| B25 | Apply verified status to `SEC-006` and `SEC-005` finding files (wording applied by Oracle; code fixed by Neo) | O | Switch |

### Tests

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B26 | G6: tests read the real `~/.config/nerd-dock/names.txt` (36 fail if it is unreadable); patch `NAMES_FILE` globally in tests | T, M | Trin |
| B27 | G1 to G5: checkbox to `Comparison` end to end; `main.py` wiring uncovered; `JevJudge._create` never run; model change while cleanup is pending; Z press after `key_up` | T | Trin |
| B28 | `tests/test_ibus_engine.py:7` imports IBus without `gi.require_version` | T | Neo |
| B29 | Model behavior under the cleanup rubric (and live prompt instructions) has not been systematically evaluated against live providers | T, C | Trin / Owner |

### Structure, tooling and records

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B30 | Separate the shared prompt and request contract from the Gemini adapter in `cleanup.py`, box formatting from `comparison.py`, model wiring from `main.py`; import `CleanupError` from `cleanup_error` everywhere | M | Morpheus, Neo |
| B31 | Decide with owner whether `make setup` should enforce `PYTHONNOUSERSITE=1` (SDLC mechanism change); today `~/.local` site-packages can mask missing venv deps | D | Owner, Tank |
| B32 | `CLAUDE.md` "Single test" line calls `venv/bin/python3 -m pytest` directly instead of `bobp make test ARGS=...` (SDLC §10.4; owner-owned file) | D | Owner |
| B33 | Clean `mise install` and fresh OS bootstrap unverified; `radon` never fails `lint` | D | Tank |
| B35 | Full refresh of `docs/PRD.md`: top sections still describe the retired `nerd-dictation` tray controller and Sprint 2 cleanup wording; rewrite around the current streaming/cleanup/prompt app | O, T, C | Cypher |
| B36 | `docs/TEST_STRATEGY.md` still names only the `agy` real-contract probe | O | Trin |

### Usability

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B38 | With every box unchecked, choosing Best or First, or turning Cleanup on, says `"Cleanup model not set up. Sign in to its CLI, or add its API key."` and Cleanup stays off without naming cause/fix (check a box; or missing TypeSafe key for Best) | U | Neo |
| B39 | The window does not show who receives text under Best or First: with Compare off the checkboxes are hidden, the Cleanup model row has no explanation, and `"Also run the other models"` suggests switching Compare off stops them | U | Smith, Neo |
| B40 | Toggling a checkbox or a new answer rebuilds every box, so keyboard focus and scroll position are likely lost; checkbox and copy icon are named only by tooltips. Code reading only | U | Trin to check |
| B41 | Some errors give no next step or show an exception class name (`"Jev failed (...)"`, `"names.txt cannot be read (...)"`, `"Every model is unchecked or not set up."`, unsaved-checkbox warning) | U | Neo |
| B42 | Best and First can show only `"Cleaning text…"` / `"Evaluating prompt…"` for up to about 45 s, with no progress when Compare is off | U | Neo |
| B43 | User guide: copying an answer after a Jev failure needs Compare already on; removal of filler `"like"` is not mentioned | U | Oracle |
| B44 | After checking a box while `models-off` is unreadable, the warning still says no model is checked (extends B11) | U | Neo |

# Backlog carried out of Sprint 3

Collected 2026-12-05 by Oracle from the Sprint 3 close reviews. Nothing here is scheduled.
Cypher sets priority (below) and Mouse moves items to `task.md` at planning.

Sources: **T** Trin (`UAT_PLAN_SPRINT3.md`), **M** Morpheus (close-out review and
`agents/morpheus/state.md`), **S** Switch (`agents/switch/`), **N** Neo
(`agents/neo/state.md`), **D** Tank (`agents/tank/state.md`, `docs/SDLC.md` section 9),
**O** Oracle (this groom), **U** Smith (close-out user test).

## Sprint 3 launch record

Cypher, 2026-12-05. **Sprint 3 is launched and closed.** Version stays 0.4.0, with no release
note (owner's decision). Commit and push to `main` were requested by the owner and were still
pending when this was written.

- **Owner:** "that's working really well. I think we have most of what we need here. I'll have a
  few follow-ups."
- **Gates:** Trin PASS, Morpheus APPROVE, Tank conforms, Oracle groomed, Smith APPROVE, retro
  in `RETRO_SPRINT3.md`. Switch reported no blocking findings before the close-out fixes; its
  final pre-push pass was still running when this was written.
- **Limits:** planning gates were not run and there are no Sprint 3 stories, so this launch is
  not checked against acceptance criteria. Smith's approval was not a live test. Error paths and
  the fixes made after review have not been tried live.

## Priority

Proposed order, by user risk and value. Nothing is sized or committed to a sprint, and the
owner's follow-ups may change it.

| Rank | Items | Why |
|---|---|---|
| 1 | B1 | Dictation can silently go to a provider the owner did not choose |
| 2 | B39 | Under Best or First the window does not show who receives the text |
| 3 | B38 | A dead end: the message names neither the cause nor the fix |
| Next | B19, B7 | Mic can stay on; a checked model can be dropped without a reason (needs the owner's decision) |
| Then | B26, B18, B35 | Tests depend on the owner's `names.txt`; unaudited dependencies; stale PRD and no stories |
| Unranked | All others | Rank at planning |

**Owner's follow-ups:** announced, not yet specified. No items are recorded for them until the
owner describes them.

**Added 2026-12-07:** B45 (owner: "unacceptable but back log it we'll fix later") and B46
(owner: deal with it later). Neither is ranked against the table above yet.

**From the retro** (proposed ways of working, not backlog items): review each increment before
starting the next; open the board and short stories at sprint start, even for owner-driven work;
fix the cause and ask before adding a fallback; treat thinking aloud as a question, not a change
request.

## High priority

| ID | Item | Source | Owner |
|---|---|---|---|
| B1 | `model_choice.py:17-20`: an unreadable saved choice silently uses Codex, so dictation can go to a provider the owner did not choose. An unknown saved name does the same, and a failed save is only logged. Breaks the fail-loud rule (ADR-0009, ADR-0013) | M, T, N; failed save: O | Neo |
| B45 | **Bluetooth mic is unusable** (Pixel Buds Pro 2, Intel AX211). Super+Z switches the buds to headset mode and back, and the voice link fails: dropped or silent recordings, buds disconnecting, words clipped for about 1 s at the start. Reproduced with `parec` alone, so below Nerd-Dock: failed 1 of 5 (default LC3-SWB), 2 of 10 (mSBC), 3 of 10 (held in headset mode). Logs: `spa.bluez5: Failure in Bluetooth audio transport`, `hci0: corrupted SCO packet`. Untried: 5 GHz Wi-Fi (was 2.4 GHz), buds multipoint off, recording from a non-Bluetooth mic while the buds only play | Owner; 2026-12-07 | Neo, Tank |

## Defects and robustness

| ID | Item | Source | Owner |
|---|---|---|---|
| B2 | D5: the verdict is read from the model selected when the result is applied, so changing model mid-cleanup can attach an earlier run's verdict | T, M | Neo |
| B3 | D6: the recovery path (copy only) never shows the Best or First verdict | T | Neo |
| B4 | First diff of each comparison box still runs on the GTK thread, and Best recomputes all once when scores arrive (about 430 ms at 4,133 characters; 3 s per pass at 6,000 synthetic) | M, T | Neo |
| B5 | Codex lock wait has no timeout while its deadline is already running; a straggler can use up the next passage's time, kill the warm server and report a sign-in or usage error | M | Neo |
| B6 | A superseded Best run still blocks the next passage's cleanup, up to 40 s | M | Neo |
| B7 | A checked model that is not set up is silently dropped; its box says "Not run." with no reason. Needs the owner's decision on how loud to be | M | Cypher, Neo |
| B8 | `model_race.py` turns an unexpected exception into "Failed." without logging its type | M | Neo |
| B9 | The `models-off` write is not atomic | M, T | Neo |
| B10 | A dangling `names.txt` symlink counts as no file | M, T | Neo |
| B11 | The unreadable-switches message says "no model is checked", but a single chosen model stays checked and runs | T | Neo |
| B12 | A `names.txt` error resets the warm Gemini or Codex process, so the next cleanup starts cold | T | Neo |
| B13 | `window.py:57` Cleanup subtitle "Correct grammar after stopping." no longer describes cleanup | M | Neo |
| B14 | After stopping a stuck hold with the window's Stop button, the portal still counts the key as held, so the next press may be ignored. Code reading only, not tried | O | Trin to check |
| B15 | `make install` while a hold-mode app runs gives Super+Z back to GNOME until the app restarts | N | Neo |
| B16 | A key released before the server connects: captured audio is not sent | N | Neo |
| B17 | Start at login has not been verified after a real re-login | N | Trin |
| B46 | "Cleanup skipped: final words were not confirmed" shown although all words arrived, with Nerd-Dock itself focused. Cause not found. Related: a tap released before the server connects also shows it (see B16) | Owner; 2026-12-07 | Neo |

## Security

| ID | Item | Source | Owner |
|---|---|---|---|
| B18 | SEC-007: Python dependencies unlocked and unaudited; add a lockfile and `security-scan-python`, record in SDLC; consider `typesafe-sdk<0.8` | S, D | Switch, Tank |
| B19 | SEC-008: mic can stay on if Super comes up first with no text field focused. The limitation is now in the user guide; decide whether more is wanted. The finding's "maximum hold time" option is a timer fallback, which the owner's rejection of a watchdog bears on. Manual release-order check outside a text field and with a quick tap | S | Smith, Trin |
| B20 | Model output may contain newlines, DEL or C1 characters; spoken punctuation makes model-written newlines and `/commands` in a terminal more likely | S | Switch, Neo |
| B21 | `model-on` accepts any model name over D-Bus | S | Neo |
| B22 | `~/.config/nerd-dock/names.txt` is mode 644; 600 suits personal names | S | Owner |
| B23 | `.githooks/pre-commit` uses the older `gitleaks protect --staged` form (works with 8.30.1) | S | Tank |
| B24 | Provider-side retention and data terms (including Tinker and TypeSafe) were outside the review | N, S | Switch |
| B25 | Apply status to SEC-006 and SEC-005 finding files after verification (wording applied by Oracle; code fixed by Neo) | O | Switch |

## Tests

| ID | Item | Source | Owner |
|---|---|---|---|
| B26 | G6: tests read the real `~/.config/nerd-dock/names.txt` (36 fail if it is unreadable); patch `NAMES_FILE` | T, M | Trin |
| B27 | G1 to G5: checkbox to `Comparison` end to end; `main.py` wiring uncovered; `JevJudge._create` never run; model change while cleanup is pending; Z press after `key_up` | T | Trin |
| B28 | `tests/test_ibus_engine.py:7` imports IBus without `gi.require_version` | T | Neo |
| B29 | Model behavior under the new rubric has not been evaluated | T | Trin |

## Structure, tooling and records

| ID | Item | Source | Owner |
|---|---|---|---|
| B30 | Separate the shared prompt and request contract from the Gemini adapter in `cleanup.py`, box formatting from `comparison.py`, model wiring from `main.py`; import `CleanupError` from `cleanup_error` everywhere | M | Morpheus, Neo |
| B31 | Decide whether `setup` should set `PYTHONNOUSERSITE=1`; today it can be satisfied from `~/.local` | D | Owner, Tank |
| B32 | `CLAUDE.md` "Single test" line calls the venv's pytest directly instead of `make` | D | Owner |
| B33 | Clean `mise install` and fresh OS bootstrap unverified; `radon` never fails `lint` | D | Tank |
| B34 | SDLC section 1 describes a GJS Shell extension; there is no `extension/` directory. Mark it as not built or remove it | O | Tank |
| B35 | `docs/PRD.md` still describes cleanup as Gemini through `agy`; no Sprint 3 stories exist | O, T | Cypher |
| B36 | `docs/TEST_STRATEGY.md` still names only the `agy` real-contract probe | O | Trin |
| B37 | `task.md` still shows the Sprint 2 board | O | Mouse |

## Usability

| ID | Item | Source | Owner |
|---|---|---|---|
| B38 | With every box unchecked, choosing Best or First, or turning Cleanup on, says "Cleanup model not set up. Sign in to its CLI, or add its API key." and Cleanup stays off. The cause and fix (check a box) are not named. Best without a TypeSafe key gets the same message without naming the key. Unchecked case reproduced with fake models | U | Neo |
| B39 | The window does not show who receives text under Best or First: with Compare off the checkboxes are hidden, the Cleanup model row has no explanation, and "Also run the other models" suggests that switching Compare off stops them | U | Smith, Neo |
| B40 | Toggling a checkbox or a new answer rebuilds every box, so keyboard focus and scroll position are likely lost; the checkbox and copy icon are named only by tooltips. Code reading only | U | Trin to check |
| B41 | Some errors give no next step or show an exception class name: "Jev failed (...)", "names.txt cannot be read (...)", "Every model is unchecked or not set up.", the unsaved-checkbox warning | U | Neo |
| B42 | Best and First can show only "Cleaning text…" for up to about 45 s, with no progress when Compare is off | U | Neo |
| B43 | User guide: copying an answer after a Jev failure needs Compare already on; removal of filler "like" is not mentioned | U | Oracle |
| B44 | After checking a box while `models-off` is unreadable, the warning still says no model is checked (extends B11). Warning persistence reproduced with a fake setup | U | Neo |

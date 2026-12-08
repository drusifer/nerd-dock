# Backlog carried out of Sprint 4

Maintained 2026-12-08 by Cypher from `docs/sprints/RETRO_SPRINT4.md` and carried-forward items
from `docs/sprints/BACKLOG_SPRINT3.md`. Nothing here is scheduled or committed to a sprint yet;
Cypher sets priority below and Mouse moves selected items to `task.md` at sprint planning.

Sources: **T** Trin (`UAT_PLAN_SPRINT3.md`, `UAT_PLAN_SPRINT4.md`), **M** Morpheus (code reviews
and `agents/morpheus/state.md`), **S** Switch (`agents/switch/`), **N** Neo (`agents/neo/state.md`),
**D** Tank (`agents/tank/state.md`, `docs/SDLC.md` §9), **O** Oracle (closeout grooming), **U** Smith
(user tests), **C** Cypher (product review & triage), **Owner** (direct feedback).

---

## Sprint 4 launch record

Cypher, 2026-12-08. **Sprint 4 (`REQ-PROMPT-1`, Prompt command) is LAUNCH-READY and closed in
source.** Version stays `0.4.0` in `pyproject.toml`, no `CHANGELOG.md` exists (none created), and
no `make run`, `make install`, `git commit`, or `git push` was performed (all remain owner-owned
release actions per `docs/SDLC.md` §6–§7).

- **Stories verified (`*pm review Sprint 4`):** All acceptance criteria across `STORY-NDOCK-11`,
  `STORY-NDOCK-12`, `STORY-NDOCK-13`, and `STORY-NDOCK-14` (`docs/sprints/USER_STORIES_SPRINT4.md`)
  verified against evidence with zero deferred P0 defects and zero open High/Critical security findings.
- **Gates passed (0 failed gates across Stages 0–3):**
  - **Stage 0 & 1:** SDLC gate passed; Smith Gate 1 (`STORIES` 4S/2A) & Gate 2 (`ARCH` 6S);
    Switch Gate 2b design clear (`SEC-009`/`SEC-010` scheduled into Phases 1–3); Morpheus Step 3a
    plan review (`PLAN` 4S/2A).
  - **Stage 2 (Phases 1–3):** Trin UAT **15/15 scenarios PASS** (`docs/sprints/UAT_PLAN_SPRINT4.md`;
    `325 passed, 1 skipped`, **90% coverage**, 14 real-GTK tests green on unlocked desktop;
    `make lint` `10.00/10`, all 206 Sprint 4 blocks radon ≤ B, `CleanupMode.finish` reduced C → B(9));
    Switch Gate 5a clear across all 3 phases (`SEC-009` Medium **Fixed**, `SEC-010` Low **Fixed**,
    `SEC-004` intact, `bandit` clean, `gitleaks` 0 leaks across 247 commits, 0 accepted risks);
    Morpheus code reviews approved across all 3 phases (`LOOP_IMPL` all `S`).
  - **Stage 3:** Tank `*devops sdlc-check` conforms (clean-copy `PYTHONNOUSERSITE=1` rebuild,
    resolved `B34` → `rubric SDLC` all `PASS`); Oracle `*ora groom` (`ARCH`, `DECISIONS`
    `ADR-0014`/`0015` Accepted, `PRD`, `USER_GUIDE`, `README`, 3 `LESSONS`, `rubric DECISION` all
    `PASS`); Smith `*user test Sprint 4` → `*user approve` (`rubric UAT` all `S`, 3/3 Sprint 4
    lessons `PASS`, zero UX blockers); Mouse `*sprint retro` (`docs/sprints/RETRO_SPRINT4.md`).
- **Honest limits (per `docs/SDLC.md` §6–§7):**
  - Source-complete verification only: agents did **not** run live LLM/Jev provider calls against
    Codex, Claude, Gemini (`agy`), Inkling, or Jev, nor did agents run desktop `make run` or
    `make install`.
  - Real-provider prompt quality, runtime latency, live tool-less behavior against external
    services, and real-app IBus/Wayland insertion remain **owner-verified** after `make run` /
    `make install`.
  - Git commit, push, version bump, and pipx reinstall remain the owner's decision.

---

## Resolved in Sprint 4

Items from `BACKLOG_SPRINT3.md` closed during Sprint 4 implementation or closeout:

| ID | Item | Resolution in Sprint 4 |
|---|---|---|
| B5 | Codex lock wait had no timeout while its deadline was already running | **Resolved (`SEC-009`):** `CodexCleaner.clean()` now acquires `_io_lock` with `timeout=max(0.0, deadline - time.monotonic())` (`nerd_dock/codex_server.py:161-163`). |
| B12 | A `names.txt` error reset the warm Gemini or Codex process | **Resolved (`SEC-009` / `SEC-010` #6):** `request_text()` pre-validates before `_io_lock` / warm server startup in both `CodexCleaner` and `AgyCleaner` (verified by `test_reset_clears_profile_and_invalid_inputs_do_not_touch_warm_agy`). |
| B34 | `docs/SDLC.md` §1 described a GJS Shell extension with no `extension/` directory | **Resolved (Tank closeout, 2026-12-08):** §1 updated to mark the Shell extension column planned / not yet built; `rubric SDLC` `TRUE=PASS`. |
| B37 | Root `task.md` still showed the Sprint 2 board | **Resolved (Mouse planning, 2026-12-08):** Sprint 3 archived to `docs/sprints/TASK_SPRINT3.md`; root `task.md` tracks Sprint 4 cleanly. |

*Partial resolution note:* **B20** (output control chars & terminal newlines) was partially closed
in Sprint 4 via `SEC-010` #1 (DEL `0x7F` and C1 `0x80`–`0x9F` rejected in `validated_text()`) and
`SEC-010` #7 (terminal newline risk for multi-line prompt answers documented in `docs/USER_GUIDE.md`);
the remaining spoken-punctuation / terminal-newline question stays tracked under `B20` below.

---

## Prioritized Backlog Order

Ranked by user risk, privacy/trust impact, reliability, and engineering leverage. Nothing is
sized or committed to a sprint yet; owner live-test feedback after `make run`/`make install` may
re-order these.

| Priority | Rank | Items | Rationale |
|---|---|---|---|
| **P0 — Critical / Owner-flagged** | 1 | **B45** | Owner-flagged "unacceptable" Bluetooth headset mic failure (audio transport / SCO link); blocks wireless headset dictation entirely. |
| **P0 — Privacy / Fail-loud** | 2 | **B1** | Unreadable or unknown saved model choice silently falls back to Codex — dictation or prompts can silently route to a provider the owner did not choose (violates ADR-0009 / ADR-0013). |
| **P1 — High user clarity & trust** | 3 | **B39**, **B38** | Under **Best** or **First** with Compare off, the window hides who receives dictated text (`B39`); with all boxes unchecked, setup errors hide both cause and fix (`B38`). |
| **P1 — Security & supply chain** | 4 | **B18 (`SEC-007`)**, **B19 (`SEC-008`)** | Python dependencies remain unlocked/unaudited with no vulnerability scan target (`B18`, SDLC mechanism change); open-mic release-order edge case (`B19`) needs UX/owner decision. |
| **P1 — Live reliability** | 5 | **B46**, **B16**, **B6** | Unexplained `"final words were not confirmed"` drop (`B46` / `B16`) and superseded Best run blocking next passage up to 40 s (`B6`) directly hurt dictation reliability. |
| **P2 — Test & CI determinism** | 6 | **B50**, **B26**, **B49** | Locked GNOME Wayland stalls 2 frame-clock GTK tests (`B50`, Sprint 4 friction); 36 tests still read the owner's real `~/.config/nerd-dock/names.txt` (`B26`/G6); cover `model_race.py:117` (`B49`). |
| **P2 — Prompt-mode & UX polish** | 7 | **B47**, **B48**, **B7**, **B2**, **B3**, **B11**, **B44** | Quick Sprint 4 prompt polish (`USER_GUIDE.md` Sounds table `B47`, `compare_pane.py` prompt tooltips `B48`), plus multi-model status/verdict consistency (`B2`, `B3`, `B7`, `B11`/`B44`). |
| **P2 — Docs, SDLC & governance** | 8 | **B35**, **B31**, **B32**, **B25** | Refresh stale `docs/PRD.md` (`B35`); owner decisions on `PYTHONNOUSERSITE=1` in `setup` (`B31`) and `CLAUDE.md` pytest line (`B32`); close `SEC-005`/`SEC-006` status fields (`B25`). |
| **P3 — Engineering hygiene & lower-priority polish** | 9 | **B4**, **B51**, **B9**, **B10**, **B8**, **B30**, **B27**, all remaining items | Off-GTK-thread diff (`B4`), `Dictation.sync` C(14) refactor (`B51`), atomic `models-off` writes (`B9`), dangling `names.txt` symlink (`B10`), structural splits (`B30`), and remaining low-risk items — rank during sprint planning. |

**From the Sprint 4 retro (ways of working & owner actions, not backlog items):**
- Keep root `task.md` top `Status` header updated alongside every `phase <N>` / `phase close` marker (*Mouse*).
- Preserve upfront Stage 1–3 gates (Gate 1/2/2b + offline CLI `config/read` probes + per-phase UAT/Security/Lead gates) for all Tier 1 work (*All personas*).
- Owner live verification after release decision: run `make run` or `make install` and test `prompt ...` end-to-end against live Codex, Claude, Gemini (`agy`), Inkling, and Jev providers in real desktop fields (*Owner*).

---

## New Items from Sprint 4

| ID | Item | Source | Suggested Owner |
|---|---|---|---|
| B47 | `docs/USER_GUIDE.md` Sounds table (line 116): extend `"Cleanup improved the text"` to also note that inserting a prompt answer plays `audio-volume-change` | U, O | Oracle |
| B48 | `nerd_dock/compare_pane.py`: tailor copy (`Copy <name>'s text`) and locked-model (`<name> is the chosen cleanup model`) tooltips when displaying prompt answers so wording matches prompt mode | U | Neo |
| B49 | Add unit test covering `nerd_dock/model_race.py:117` (defensive `MAX_INPUT_CHARS` length guard, currently the sole uncovered line in `model_race.py`) | T, N | Trin / Neo |
| B50 | Stabilize locked-screen frame-clock GTK tests in `tests/test_cleanup_window.py` (`test_real_cleanup_action_persists_and_is_independent` and `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`) so active GNOME ScreenSaver does not stall them (e.g., `gtk-enable-animations=False` or deterministic pumping) | D, N | Neo / Trin |
| B51 | Reduce `Dictation.sync` complexity below radon grade C (currently C(14), the sole remaining grade-C function after `CleanupMode.finish` was reduced to B(9) in Sprint 4) | M, D | Neo |

---

## Carried-Forward Items from Sprint 3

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

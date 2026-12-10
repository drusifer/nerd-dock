# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-08 Sprint 4 (`REQ-PROMPT-1`): Prompt command — when Cleanup is on and a
  completed dictation starts with standalone `prompt`, strip trigger + separator and
  evaluate the body across selected cleanup LLM(s) (single, First, Best/Jev, Compare).
- Tier 1 feature crossing all adapters and a primary security trust boundary.
- Standing HCI invariants: preserve live preview and never delete committed text
  (SEC-004), distinct prompt vs cleanup status/recovery copy, compact 420px window
  allocation, and explicit user-triggered copy recovery.
- 2026-12-02 Sprint 2 baseline: Cleanup toggle, native inline preview, explicit
  recovery, and compact window layout remain the UX foundation.

## Current Task
**Status:** Settings panel (server, key, models) `*user test`: REJECT, 2026-12-09 (code only, not run; owner rule).
- Blocking: `server_config.py:41-52` problems name STT_ variables and a file beside the Address/API key boxes. Proposed wording in CHAT.md; Neo also updates test_server_config, test_settings:143, guide:612.
- Optional: plainer MODELS_NOTE and model-name error; SERVER_NOTE "A new server needs its own API key."
- Next: re-check wording only, then approve.

### Previous task (Sprint 5 Close)
**Status:** Sprint 5 Close (`*user test` + `*user feedback`): APPROVE, 2026-12-08 (replacement OFF; evidence-based, not seen live).
- Basis: guide, code, test sources; Trin/Tank recorded test and lint results (I ran none). No live or screenshot check (owner rule).
- Guide and on-screen `fix` messages match the code. `rubric UAT: COVER=A STEPS=S FAIL=S DATA=S EVID=A`.
- Non-blocking: (1) Compare pick on a remembered-text fix drops the "check before pasting" warning; (2) some Gemini errors say "Cleanup ... original text" during a fix; (3) guide says First/Jev status names the pick, but not for `fix`.
- Unverified: real apps, clipboard while unfocused, italics appearance.

### Previous task (Sprint 5 combined re-check)
**Status:** Sprint 5 combined re-check (automatic BackSpace `fix`; stories + ARCH + ADR-0016): APPROVE, 2026-12-08.
- `rubric STORIES: OUT=S TEST=S FAIL=A SCOPE=S SIZE=A DESIGN=A`; `rubric ARCH: BOUND=S FLOW=S FAIL=A USER=A DECS=S FEAS=A` (document review only).
- Cypher's open point: keep the success cue for SENT; it is the normal success path. Guide Sounds table must say "fix sent, check it".
- Condition for NDOCK-17 build: 17.5 UNCERTAIN also plays the failure cue and notifies (no text).
- Note: 16.9 "Select the old text and paste" does not work in terminals; prefer "Delete the old text, then paste."
- Still held: if unfocused clipboard set fails, the paste copy returns to Cypher and Smith.
- Earlier Gate 2 conditions (uncertain outcome, story rewording) are resolved.

### Previous task (Sprint 5 Gate 2, superseded design)
**Status:** Sprint 5 Gate 2 (`ARCH_SPRINT5.md`, ADR-0016 Proposed): APPROVE, 2026-12-08.
- `rubric ARCH: BOUND=PASS FLOW=PASS FAIL=PASS USER=PASS DECS=PASS FEAS=PASS` (document review only).
- Accepted: replacement ships off; all-or-nothing is honest if the owner decides with that stated.
- Must resolve before NDOCK-17 build/Close check:
  1. Delete sent but unacknowledged (ARCH s7) returns `done(False)`: contract says nothing removed,
     and "Select the old text and paste" may be false. Needs its own outcome and copy, e.g.
     "Check your field: old text may be gone. Paste the correction."
  2. Cypher rewords 17.1/17.3/17.6 from per-app to all-or-nothing if spike step 0 confirms.
- If unfocused clipboard set fails, 16.8 returns to Cypher and Smith before build.
- Next for Smith: those two checks, then Sprint 5 Close live UX test.

### Previous task (Sprint 5 Gate 1)
**Status:** Sprint 5 Gate 1 (`USER_STORIES_SPRINT5.md`, voice `fix`): APPROVE on re-check, 2026-12-08.
- `rubric STORIES: OUT=PASS TEST=PASS FAIL=PASS SCOPE=PASS SIZE=PASS DESIGN=PASS`
- Rejection points A-E resolved; no cue for bare/unchanged `fix` accepted. Document review only.
- Next for Smith: Gate 2 UX review of Morpheus's Sprint 5 architecture.

## Previous task (Sprint 4)
**Status:** Sprint 4 Close (`*user test Sprint 4` + `*user feedback`, Task C.3): APPROVE, 2026-12-08
- Desktop check: `org.gnome.ScreenSaver.GetActive` returned `(false,)` (unlocked).
- Executed `bobp make test`: **325 passed, 1 skipped, 29 warnings in 10.13s**, 90% total coverage (including all 14 real-GTK tests in `tests/test_cleanup_window.py`, 0 skipped).
- Executed isolated end-to-end UX probes (`venv/bin/python`, isolated temp dirs, zero live LLM/Jev calls, no `make run`/`install`, no `~/.config/nerd-dock/` mutation):
  - `COMMAND: parse_command 21-case probe | EXPECTED: triggers stripped, bare prompt empty, compounds/filenames/mid-sentence stay CLEANUP | ACTUAL: 21/21 exact match | HCI HEURISTIC: Error prevention & Consistency | VERDICT: PASS`
  - `COMMAND: CleanupMode + synthetic entry + real GTK NerdDockWindow/TranscriptView multi-line prompt | EXPECTED: Evaluating prompt…, context="" stripped, Answer inserted., diff=(), vadj=0.0 line 1 after append scroll | ACTUAL: all verified live on GTK | HCI HEURISTIC: Visibility of system status & Aesthetic/minimalist design | VERDICT: PASS`
  - `COMMAND: Identical-echo prompt, bare prompt, unavailable preview Copy answer, moved-on quiet recovery, non-trigger cleanup, private-field guard | EXPECTED: never "No edits needed.", explicit bare-prompt error, "Copy answer" clipboard recovery, quiet moved-on status, private-field skip before parse | ACTUAL: all 6 sub-probes matched | HCI HEURISTIC: User control & Help users recognize/recover from errors | VERDICT: PASS`
  - `COMMAND: FirstCleaner + BestCleaner (Jev) + Comparison + real GTK ComparePane | EXPECTED: zero duplicate model calls, plain untagged SAME boxes, 1-distinct Jev skip, loud Jev failure, click-to-choose updates Output text/clipboard/CHOSEN green outline/prompt status, drag-select suppresses choose | ACTUAL: all verified live on GTK | HCI HEURISTIC: Flexibility/efficiency & Recognition rather than recall | VERDICT: PASS`
  - `COMMAND: Compact 420x840 layout + Cleanup subtitle + USER_GUIDE.md cross-check | EXPECTED: controls fit without scrolling, subtitle matches, USER_GUIDE documents field-context exclusion rationale & SEC-010 #7 | ACTUAL: verified | HCI HEURISTIC: Help and documentation & Consistency | VERDICT: PASS`
- Rubrics:
  - `rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=S` (`docs/sprints/UAT_PLAN_SPRINT4.md`)
  - `rubric LESSON (Verify tool-less CLI sandboxing): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
  - `rubric LESSON (Reset Gtk.TextView vadjustment): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
  - `rubric LESSON (Locked GNOME Wayland sessions): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
- Non-blocking UX polish notes (for Sprint 4 retro / backlog):
  1. `docs/USER_GUIDE.md` Sounds table line 116 ("Cleanup improved the text") could also note prompt answer insertion plays `audio-volume-change`.
  2. `nerd_dock/compare_pane.py` tooltips (`Copy <name>'s text`, `<name> is the chosen cleanup model`) stay generic/cleanup-phrased in prompt mode (clear, low friction).
- Checked off Task C.3 in `task.md`; handed off to `@all *sprint retro`.

### Prior Sprint 4 Gates (2026-12-08)
- Sprint 4 Gate 2 (`ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`): APPROVE — `rubric ARCH: BOUND=S FLOW=S FAIL=S USER=S DECS=S FEAS=S` (all 3 non-blocking notes verified delivered at Close).
- Sprint 4 Gate 1 (`USER_STORIES_SPRINT4.md`): APPROVE — `rubric STORIES: OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`.

## Previous task (2026-12-05)
**Status:** Sprint 3 close: APPROVE (evidence-based, not seen live)
- Basis: code, `make test` 202 pass/1 skip, offline fake-model probes, user guide, owner's
  "that's working really well". App not run by instruction; settings-file error paths and
  post-review fixes untried live.
- rubric UAT: COVER=A STEPS=A FAIL=A DATA=A EVID=A
- LESSON: portal release PASS, fix-the-bug PASS, GTK polling PASS; dictated-musing FAIL
  (WHAT, CAUSE, PLACE weak) -> Oracle.
- Added B38-B44 to docs/sprints/BACKLOG_SPRINT3.md; B38 first among them.

## Earlier task (2026-12-02)
**Status:** UX correction APPROVE — compact layout verified and installed
**Assigned to:** Smith
**Started:** 2026-12-02

### Task Description
Compact the dictation window: status page dominates height, settings/help clip,
and Hold mode exposes a disabled mic-on button that conflicts with the shortcut.
Earlier source checks verified widget behavior but missed default-size allocation.
Use compact status, labelled native switch rows, shorter guidance, and a pinned
Quit control with scrolling only as a fallback for small windows/recovery.

Delivered: small48px mic/status header, native actionable SwitchRows with short
subtitles, default420x400, pinned header Quit. Hold+micOff hides irrelevant Start;
Stop remains available while listening. Removed oversized StatusPage/verbose text.
Actual GTK default and360x380recovery window rendered; full-row Cleanup activation
toggles action state after GTK transition. Image inspected: build/ux-default.png.
Allocation regression was red on original layout, green after correction; both
settings+Quit fit without default scrolling. Full105tests passed,1opt-in real-model
test skipped; lint passed, window100%covered. Existing Quit lifecycle tests pass.

Live UX probes (2026-12-02):
- COMMAND: native GTK 420x400 render/allocation | EXPECTED: settings fit |
  ACTUAL: both SwitchRows and Quit fit, screenshot inspected | HCI: visibility |
  VERDICT: PASS.
- COMMAND: native GTK 360x380 with recovery | EXPECTED: window remains usable |
  ACTUAL: size retained, recovery visible in scrollable content | HCI: flexibility |
  VERDICT: PASS.
- COMMAND: Hold+micOff/on and toggle mode widget probes | EXPECTED: relevant
  controls only | ACTUAL: Start hidden in Hold idle, Stop while listening |
  HCI: consistency | VERDICT: PASS.
- COMMAND: actual Cleanup SwitchRow.activate, GTK event loop | EXPECTED: action
  changes | ACTUAL: on/off states reflected; persistence test passes |
  HCI: user control | VERDICT: PASS.
- COMMAND: bobp make run then Quit and installed gapplication launch | EXPECTED:
  current usable UI | ACTUAL: fresh compact window, saved Hold/cleanup settings,
  Quit exit0, installed app reopened | HCI: recovery/discoverability | VERDICT: PASS.

### Progress
- [x] STORIES: OUT=A TEST=A FAIL=S SCOPE=A SIZE=A DESIGN=A.
- [x] Three bounded outcomes have explicit dependencies and observable failure paths.
- [x] Gate 2 ARCH: BOUND=A FLOW=S FAIL=S USER=S DECS=A FEAS=A.
- [x] Architecture distinguishes processing from listening, leaves live text on
  failures and requires explicit recovery when automatic replacement is unsafe.
- [x] SEC-004 revision reviewed: Cleanup-on native inline preview remains visible
  while speaking and commits once after cleanup; default-off immediate commits.
  The owner asked visible words, not a requirement to destructively edit already
  committed text. Window/help must explain the preview timing and fallback.
- [x] Live source UAT is complete separately from the earlier specification reviews.
- [x] Final actual GTK app/window and private native client/controller/Gemini
  receipt reconciled: visible words, correction, failure/navigation/focus once,
  no other-field mutation and explicit recovery. See sprint2_acceptance.md.
- [x] UAT COVER=A STEPS=A FAIL=S DATA=S EVID=A; no source UX blockers.

### Blockers
None

### Oracle Consultations
None yet

## Next Steps
### Immediate Next Action
None for Sprint 5; re-test if replacement is ever enabled.

### Waiting On
- Owner's try of `fix` and risk decision (NDOCK-15/17)

---
*Last updated: 2026-12-08*

- 2026-12-09 Sprint 5 fix amendment (local find-replace) Gate 1+2: APPROVE, docs only. rubric STORIES: OUT=A TEST=A FAIL=S SCOPE=A SIZE=A DESIGN=S; ARCH: BOUND=A FLOW=A FAIL=S USER=S DECS=A FEAS=A. Seven non-blocking notes in CHAT.md.

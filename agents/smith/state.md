# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-02 Sprint 2: owner requires live words, then post-stop grammar cleanup
  through Gemini/agy, controlled by a separate remembered Cleanup switch.
- Story review covers docs/sprints/USER_STORIES_SPRINT2.md, STORY-NDOCK-8..10.
- Preserving the live original on any failed/unsafe replacement is the failure
  baseline; explicit recovery is required. Unsupported input contexts are not
  claimed to support automatic rewriting.

## Current Task
**Status:** Sprint 3 close: APPROVE (evidence-based, not seen live), 2026-12-05
- Basis: code, `make test` 202 pass/1 skip, offline fake-model probes, user guide, owner's
  "that's working really well". App not run by instruction; settings-file error paths and
  post-review fixes untried live.
- rubric UAT: COVER=A STEPS=A FAIL=A DATA=A EVID=A
- LESSON: portal release PASS, fix-the-bug PASS, GTK polling PASS; dictated-musing FAIL
  (WHAT, CAUSE, PLACE weak) -> Oracle.
- Added B38-B44 to docs/sprints/BACKLOG_SPRINT3.md; B38 first among them.

## Previous task (2026-12-02)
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
Layout correction complete. Updated build installed/restarted through bobp make
run and installed app reopened. Next: owner's normal usage feedback. No commit,
push or version change. Preserve compact native controls and actual allocation
regression checks for future additions; widget existence alone misses clipping.

After implementation, run actual window/IBus acceptance probes, record commands
and evidence, and reject any claim of application compatibility backed only by mocks.
Final live evidence must exercise native preedit ownership, focus-loss and model
failure original finalization exactly once, plus absence of document deletion.
That source evidence now passes. Next: Mouse retrospective and Cypher source
launch; installation, physical mic/shortcut/all-app validation remain separate.

### Waiting On
None

### Planned Work
- [ ] No planned work

---
*Last updated: 2026-12-02*

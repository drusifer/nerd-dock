# Neo state

## Context
- **Recent decisions:** Output text clears on each Super+Z (`CleanupMode.begin`);
  `transcript.py` is one string (Morpheus). Settings window edits the cleanup rules and
  names. Clicking a preview puts it in Output text and the clipboard, never the field
  (SEC-004). Cleanup prompts assume a software developer's technical conversations,
  without forcing words into commands.
- **Key findings:** Bluetooth mic failures reproduce with plain `parec`, outside
  Nerd-Dock (B45). "Final words were not confirmed" cause unknown (B46). A failed cue no
  longer mutes later cues. The underline was removed early because the input method was
  restored before cleanup had the words (fixed in `dictation.py` `_ended`).
- **Important notes:** Owner rules: TDD (failing unit test first, suite once); no manual,
  live or screenshot testing unless asked; ask Morpheus about small decisions; never use
  or drop `stash@{0}` unless told; commit and push only when asked. Run with `make run`
  (logs go to that terminal). Do not edit files in `~/.config/nerd-dock/`.

## Current Task
- **Status:** Complete
- **Assigned to:** Neo
- **Started:** 2026-12-07
- **Description:** Settings, click-to-choose, developer rubric, underline and sound
  fixes, Output text clear-on-start; commit and push to main.
- **Progress:** 223 passed, 1 skipped; lint clean. Owner asked to commit and push.
- **Blockers:** None
- **Consultations:** Morpheus approved the clear-on-start fix.

## Next Steps
- **Immediate next action:** None; wait for the owner's next request.
- **Waiting on:** Owner trying the underline fix and Output text in real use.
- **Planned work:** Only if asked: B45 Bluetooth mic, B46 unconfirmed final words
  (`docs/sprints/BACKLOG_SPRINT3.md`). Unverified: Output text auto-scroll during one
  very long dictation.

---
*Last updated: 2026-12-07*

# Neo state

## Context
- **Recent decisions:**
  - Sprint 4 closed. Sprint 5 Phase 1 (`fix`, paste only, nothing removed) is built.
  - New modules: `voice_command.py` (modes and parser, from `prompt_command.py`), `fix_command.py`, `box_memory.py`, `fix_delivery.py`. `main.py` shares the engine's `BoxMemory` with `CleanupMode`.
  - `box_memory` has one `disturbed()` event (key, focus, reset, disable): it forgets typed text and report together.
  - Words buried inside the box give no target, so remembered text is used. An overflow dictation clears remembered text. Picking an unchanged compare box keeps the spoken words. A fix answer arriving in a private field drops the preview and writes nothing.
  - A `fix` with no correction leaves remembered text unchanged (ARCH §4; story 16.7 words it differently).
- **Key findings:**
  - `field_replace.ENABLED` gates both removal and the 30 s hold. SEC-012 handled by `Source.at_cursor`. SEC-011's "refuse after one UNCERTAIN" not built (ARCH §5 drops it); Switch to confirm.
  - Risk for Phase 2: a report ending with the spoken words is stripped even if the client left the preview out, so genuine identical earlier text would be dropped from the target and BackSpace length must not assume otherwise.
  - Risk, unverified: GNOME may ignore a clipboard write while Nerd-Dock is unfocused (ARCH §7); **Copy correction** is the fallback.
  - Literal non-breaking spaces cannot be matched by Edit; use `\N{NO-BREAK SPACE}` (ruff RUF001 rejects literals anyway).
- **Important notes:** Owner rules: strict TDD; builds through `bobp make <target>`; no manual/live/screenshot testing; never touch `stash@{0}` or `~/.config/nerd-dock/`; no commit or push unless asked.

## Current Task
- **Status:** DONE 2026-12-09: replacement switched on (`field_replace.ENABLED = True`) on the owner's recorded acceptance (expires 2027-03-09); off-mode tests pin False; docs updated. 652 passed, 1 skipped; lint clean. Not committed.

## Next Steps
- Owner's NDOCK-15 try on throwaway text. Any wrong removal, or expiry on 2027-03-09, sets `ENABLED = False`.

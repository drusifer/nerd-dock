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
- **Status:** DONE 2026-12-09 (*swe impl, bloop one phase): Settings shows/edits the speech server (stt.env) and each provider's model (new `model_names.py`, `models.env`; `fields.py`). Trin D1/D2 fixed (all values checked before any write; `server.problem` shown in Settings). 699 passed, 1 skipped; lint clean. Uncommitted; handed to Switch (then Morpheus, Smith).
- Decisions: only edited fields are written (so the legacy key is never copied); model read per request (Gemini warm process reset on change; Jev passes `model=` per call); invalid hand-edited model name falls back to built-in; `AgyCleaner(model=)` removed.
- Earlier same day: renamed to SaySo, released 0.7.0.

## Next Steps
- Wait for gate findings. If none, done; no commit unless the user asks.
- Tank: pyproject metadata, workflow, SDLC (still says nerd-dock/nerd_dock), `bobp update` notice.
- Cypher/Trin/Oracle docs (PRD, USER_STORIES, TEST_STRATEGY, LESSONS) still use the old name.
- Nothing installed or run live. Older note above about `~/.config/nerd-dock/` now covers `~/.config/sayso` too.
- Owner's NDOCK-15 try still open; any wrong removal, or 2027-03-09, sets `field_replace.ENABLED = False`.

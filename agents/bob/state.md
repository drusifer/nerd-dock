# Bob state

## Context
- **Recent Decisions:** Session initialized on `main` (`469d31c`, Settings server and models; version `0.7.0`).
- **Key Findings:**
  - `docs/SDLC.md` is present (Stage 0 SDLC Gate passes). It still says Nerd-Dock in places.
  - User asked for `/sprint Windows support, try Qt`. Not yet planned: two answers are needed first.
  - Earlier analysis: IBus and the GNOME portal stay on Linux; Windows needs text entry, hotkey, mic capture, sounds, setup and CLI pipe handling (`select` does not work on Windows pipes). `pynput` + `sounddevice` + PySide6 are the candidates; none is tried.
- **Important Notes:**
  - Owner rules (from SDLC and history): TDD, no manual/live/screenshot testing unless asked, never touch `~/.config/nerd-dock/`, commit/push/install/release only when asked, work on `main` unless asked for a branch.
  - Delegate persona work to persona subagents (`BOB_AGENTS.md`).
  - `via` MCP server failed to connect this session; use Grep/Read.
  - bobp reports the project was set up with 0.5.1 and 0.5.2 is installed (`bobp update` not run).

## Current Task
**Status:** Waiting on user
**Assigned to:** Bob
**Started:** 2026-12-09

### Task Description
Initialize Bob Protocol, then start Windows support sprint planning with Cypher (`*pm story`).

### Progress
- [x] Verified setup, `agents/PROJECT.md`, `docs/SDLC.md`, `agents/CHAT.md`
- [x] Logged requests, posted readiness and team greeting
- [ ] User answers: Windows test machine; Qt on Linux too or only on Windows

### Blockers
None

## Next Steps
### Immediate Next Action
With the user's answers, spawn Cypher for `*pm story sprint-6` (Windows support, Qt), then follow the `sprint` skill Stage 1 gates: Smith, Morpheus, Smith, Switch, Mouse, Morpheus.

### Waiting On
User's two answers.

---
*Last updated: 2026-12-09*

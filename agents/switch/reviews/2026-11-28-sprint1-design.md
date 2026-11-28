# Security Review: Sprint 1 design (IBus engine, GTK 4 app, Shell extension)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-11-28 / Switch
- **Target and version:** Design in `docs/sprints/USER_STORIES_SPRINT1.md` (architecture section) and `docs/DECISIONS.md` ADR-0001 to 0004; no code yet
- **Assurance level:** L2 standard. A component that sees every keystroke and a microphone stream to a LAN server justify more than a baseline.
- **Findings:** 4 total: Critical 0, High 0, Medium 1, Low 2, Info 1
- **Related work:** STORY-NDOCK-1 to 7

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | Implement the engine's key handler as a pure pass-through that never reads, logs or stores key values (SEC-001); add a test that it returns `False` and logs nothing | Phase 2 |
| Switch | Review the Phase 2 diff against SEC-001, and the Phase 5 extension against SEC-003 | Phase 2 and Phase 5 security gates |

## Scope and Threat Model

- **In scope:**
  - The IBus engine (key events in, committed text out).
  - Exported `GApplication` actions on the session bus.
  - Portal use (GlobalShortcuts, Background, host Registry).
  - The Shell extension running inside gnome-shell.
  - Install targets (desktop file, IBus component).
- **Out of scope:** the server and its transport (plain `ws://` on the LAN; unchanged and recorded in pi-patch), and `StreamingSTT` (unchanged).
- **Assets worth protecting:**
  - Keystrokes the owner types while the engine is active.
  - Microphone audio and transcripts.
  - The API key in `~/.config/pi-patch/stt.env`.
  - The integrity of text inserted into the owner's apps.
- **Entry points and trust boundaries:**
  - The IBus daemon delivers key events to the engine.
  - Any session-bus process can activate app actions.
  - The server sends words that get committed.
  - The extension runs with gnome-shell's privileges.
- **Threats considered (STRIDE):**
  - *Information disclosure*: keystroke capture by the engine; transcripts in logs or notifications.
  - *Tampering*: a hostile process starting dictation; a malicious server committing arbitrary text.
  - *Elevation of privilege*: extension code running in gnome-shell.
  - *Spoofing*: another process claiming the app id.
  - *Denial of service*: the app crashing while its engine is active.
  - *Repudiation*: n/a, single-user desktop.

## Findings

| ID | Severity | Summary | Required handling |
|---|---|---|---|
| SEC-001 | Medium | The engine receives every key event while active, so any logging or inspection of key values would be a keylogger. | The key handler returns `False` without logging, storing or branching on the key value. No debug logging in that path. A test enforces it. |
| SEC-002 | Low | Any session-bus process can activate `start`, opening the microphone and streaming to SUPERMAN. | Accepted, the same exposure as today's `toggle`. Mitigated by STORY-NDOCK-6: every start shows a notification, and the extension icon shows the live microphone. |
| SEC-003 | Low | The extension runs inside gnome-shell with the owner's full session rights; a bug there affects the whole shell. | Keep it minimal: it only talks to `io.github.drusifer.NerdDock` over `org.gtk.Actions`, with no `eval`, no subprocesses and no network. Reviewed at the Phase 5 gate. |
| SEC-004 | Info | A compromised or spoofed server could commit arbitrary text into the focused app. | Pre-existing (the same text was typed by `ydotool`). Out of scope; the LAN-only server and API key unchanged. |

## Method and Coverage

- **Reviewed by:** manual read of the design, ADRs and stories. No code exists yet.
- **Tool results:** not run, because there is no code. The gitleaks pre-commit hook is installed (`core.hooksPath=.githooks`); `make security-scan` is run at the phase gates.
- **Not covered:** IBus component install location and per-user component trust, pending the Phase 1 spike. Re-check at the Phase 2 gate.

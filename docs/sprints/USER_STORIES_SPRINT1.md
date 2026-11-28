# Sprint 1 User Stories: Nerd-Dock the GNOME way

*   **Branch**: `main`. `docs/SDLC.md` says work happens on `main` unless the user asks for a branch.
*   **Source**: the owner, in the Claude Code session of 2026-11-28 ("correct GNOME", "Use IBus", option 2: no Flatpak, `/sprint go`). Logged in `agents/CHAT.md`.
*   **Status**: Stories approved at Smith Gate 1; architecture below awaiting Smith Gate 2

## Goal

Dictation behaves like a native GNOME feature. The owner starts and controls it from a normal app window or a keyboard shortcut, and sees at a glance in the top bar when the microphone is live. Recognised words go into the focused text field as text, through GNOME's own input-method system rather than faked keystrokes, so dictating no longer needs raw access to an input device.

## Assumptions made for the owner

- The server (`http://superman.lan:8001`) and the key file (`~/.config/pi-patch/stt.env`) stay fixed, with no settings screen.
- The old tray icon and the `ydotool` typing path are removed, not kept as fallbacks.
- Apps that cannot accept input-method text on Wayland (Chromium and Electron apps such as VS Code, unless started with `--enable-wayland-ime`) are an accepted limit, documented rather than worked around.
- The owner chooses the shortcut keys in GNOME's own prompt; Nerd-Dock suggests none.
- Background-status support for apps that aren't Flatpaks depends on GNOME. If the spike shows GNOME ignores host apps, STORY-NDOCK-5 is dropped and recorded in the retro.

---

## STORY-NDOCK-1: Dictated words land in the focused text field
**Owner:** Neo

**As** the owner,
**I want** the words I speak to appear in whatever text field has focus,
**so that** I can dictate into my everyday apps without anything faking keystrokes.

### Acceptance Criteria
1. With dictation listening and the Nerd-Dock input method active, a spoken sentence appears word by word, separated by spaces, in a focused gedit document and in a focused terminal.
2. While the input method is active, normal typing on the physical keyboard (letters, shortcuts such as Ctrl+C, Enter) works exactly as without it.
3. When dictation stops, the owner's previous input source (keyboard layout) is active again.
4. If the input method cannot be activated, nothing is typed and the owner is told which step to take (for example, to add the input source in Settings).
5. No `ydotool` or `ydotoold` process runs at any point.

## STORY-NDOCK-2: Control dictation from an app window
**Owner:** Neo

**As** the owner,
**I want** a Nerd-Dock window, opened from Activities, with Start, Pause, Resume, Stop and Cancel,
**so that** every control is somewhere obvious and keyboard-reachable.

### Acceptance Criteria
1. Searching "Nerd-Dock" in Activities opens the window.
2. The window shows the current state (Stopped, Listening, Paused, Stopping), and only the controls valid in that state can be used.
3. Closing the window does not stop dictation. Reopening it shows the live state.
4. Quitting the app from the window stops dictation and releases the microphone.
5. If the server is unreachable or the key is rejected, the window shows the reason and dictation returns to Stopped.
6. A second launch brings the existing window forward instead of starting a second copy.

## STORY-NDOCK-3: See and toggle the live microphone from the top bar
**Owner:** Neo

**As** the owner,
**I want** a top-bar icon while dictation is listening or paused, and a toggle in Quick Settings,
**so that** I always know when my microphone is live and can switch it without opening the window.

### Acceptance Criteria
1. While listening, a microphone icon shows in the top bar. It looks different while paused, and is absent when stopped.
2. The Quick Settings toggle starts dictation when stopped, and pauses or resumes it otherwise. The icon follows within half a second.
3. The extension installs with one make target and is enabled in GNOME Extensions.
4. If the Nerd-Dock app is not running, the toggle shows off. Turning it on starts the app and dictation; if that fails, the toggle returns to off.

## STORY-NDOCK-4: Toggle dictation with a keyboard shortcut
**Owner:** Neo

**As** the owner,
**I want** a system-wide shortcut that toggles dictation,
**so that** I can start and pause without reaching for the mouse.

### Acceptance Criteria
1. On first run, GNOME asks the owner to allow the Nerd-Dock shortcut and lets them pick the keys.
2. Pressing the shortcut in any app starts dictation when stopped, and pauses or resumes it otherwise.
3. If the owner declines, Nerd-Dock still works from the window and the top bar, and the window says how to enable the shortcut later.

## STORY-NDOCK-5: Background status in Quick Settings
**Owner:** Neo

**As** the owner,
**I want** Nerd-Dock listed under Background Apps with "Listening" or "Paused" while its window is closed,
**so that** GNOME itself shows that it is running and lets me stop it.

### Acceptance Criteria
1. With the window closed and dictation listening, Quick Settings → Background Apps lists Nerd-Dock with the status "Listening". It changes to "Paused" when paused.
2. Stopping Nerd-Dock from that list stops dictation and releases the microphone.
3. If GNOME does not offer this for host apps (decided by the Phase 1 spike), this story is dropped and the reason recorded. The other stories do not depend on it.

## STORY-NDOCK-6: Notifications for state changes and errors
**Owner:** Neo

**As** the owner,
**I want** a GNOME notification when dictation starts, pauses, stops or fails,
**so that** I notice changes even when the window is closed.

### Acceptance Criteria
1. Starting, pausing and stopping each show one notification naming the new state.
2. A failure (server unreachable, key rejected, input method unavailable) shows a notification with the reason.
3. Notifications appear in GNOME's notification list under "Nerd-Dock" with its icon.

## STORY-NDOCK-7: One-command install
**Owner:** Tank

**As** the owner,
**I want** `make install` to put everything Nerd-Dock needs in place,
**so that** a fresh machine works without manual setup steps.

### Acceptance Criteria
1. After `make install-system-deps` and `make install`, Nerd-Dock appears in Activities. Its input method needs no manual setup: Nerd-Dock activates it itself while dictating. (Amended after the Phase 1 spike: a runtime-registered engine is not listed in Settings, and never needs to be.)
2. Running `make install` a second time succeeds and changes nothing.
3. If a required OS package is missing, `make install` stops with a message naming `make install-system-deps`.

---

## Out of Scope
- A Flatpak or any Flathub or extensions.gnome.org publishing.
- A settings screen for the server, key, model or shortcut keys.
- Making Chromium or Electron apps accept input-method text.
- Push-to-talk (hold to dictate).
- Keeping the old tray icon or `ydotool` typing as options.

## Open Questions
1. Can Nerd-Dock switch to its input method by itself when dictation starts, and restore the previous one afterwards? Or must the owner add and select it as an input source? The Phase 1 spike answers this. Until then, STORY-NDOCK-1 AC 3 assumes automatic switching.
2. Does GNOME 51 show Background-portal status for host (non-Flatpak) apps? The Phase 1 spike answers this, and STORY-NDOCK-5 depends on it.

---

# Architecture Document: Nerd-Dock Sprint 1

*   **Status**: Draft — awaiting Smith Gate 2
*   **Author**: Morpheus
*   **Last Updated**: 2026-11-28
*   **Scope**: Sprint 1 Architecture (folded into `docs/ARCH.md` at sprint close)

---

## 1. Executive Summary & System Overview

Nerd-Dock becomes a GNOME application with these parts:
- a libadwaita window for every control;
- an IBus input-method engine that commits recognised words as text;
- GNOME notifications, plus portal-based shortcut and background status;
- a small GNOME Shell extension that shows the live-microphone state in the top bar.

The streaming client (`StreamingSTT`) is unchanged.

The drivers are the owner's choices (correct GNOME, IBus, no Flatpak) and removing the need for raw `/dev/uinput` access.

**Goals:** STORY-NDOCK-1 to 7.

**Non-goals:** Flatpak packaging, a settings UI, and Chromium or Electron input-method support.

## 2. System Context & Boundaries

| Actor or system | Boundary | Protocol |
|---|---|---|
| Owner | Desktop session | Window, Quick Settings, shortcut, microphone |
| Kyutai `moshi-server` on SUPERMAN | LAN | WebSocket (`ws://superman.lan:8001/api/asr-streaming`), msgpack, `kyutai-api-key` header |
| PulseAudio/PipeWire | Host | `parec` subprocess, raw PCM16 on stdout |
| IBus daemon | Host session (IBus's own D-Bus bus) | IBus D-Bus API: register component and engine, `CommitText` |
| GNOME Shell | Session bus | Hosts the extension; owns input-source switching |
| xdg-desktop-portal | Session bus | GlobalShortcuts, Background, host app Registry |
| Notification server | Session bus | Through `GApplication.send_notification` |

**Trust domains:**
- The Nerd-Dock process and the extension run as the owner.
- The server is trusted for transcripts only.
- Any process on the session bus can call the app's exported actions. This is the same as today's `toggle` action.

## 3. Component & Container Architecture

The extension is one container (GJS, inside gnome-shell). The rest is one Python process, `nerd-dock`.

### Component Inventory
| Component | Responsibility | Inputs | Outputs |
|---|---|---|---|
| `stt_stream.py` (unchanged) | Server address and key, mic capture, streaming protocol, session state | start, suspend, resume, stop, cancel | `state`, `last_error`, `type_text(word)` callbacks from its receiver thread |
| `ibus_engine.py` (new) | Connect to IBus; register the Nerd-Dock component and engine; activate the engine on start and restore the previous one on stop; commit words; pass every key event through unchanged | `activate()`, `restore()`, `commit(text)` on the GLib main thread | IBus `CommitText`; error string when IBus or the engine is unavailable |
| `app.py` (new) | `Adw.Application` `io.github.drusifer.NerdDock`: owns the stream, engine, window and portals; exports actions; polls state every 250 ms; sends notifications; `hold()` while dictation is live | Actions (window, extension, shortcut, `gapplication`) | Calls into the stream and engine; action states; notifications |
| `window.py` (new) | `Adw.ApplicationWindow`: status page and the five controls, bound to app actions so enabled state follows action state | State from the app | Activates app actions |
| `shortcuts.py` (new) | GlobalShortcuts portal session binding one `toggle` shortcut | Portal `Activated` signal | Calls `app.toggle` |
| `background.py` (new) | Host Registry `Register(app_id)`; Background `RequestBackground`; `SetStatus("Listening" / "Paused")` | State changes | Portal calls. Silently disabled if unsupported (spike). |
| `main.py` | Logging and `app.run()` | argv (ignored) | Exit code |
| `extension/nerd-dock@drusifer.github.io/` (new, GJS) | `QuickSettings.SystemIndicator` + `QuickToggle`; watches the app's `state` action and activates `toggle`; launches the app when not running | `org.gtk.Actions` `Changed` signal; owner clicks | `org.gtk.Actions.Activate`; app launch |
| `data/` (new) | `io.github.drusifer.NerdDock.desktop`, the IBus component XML, the icon | — | Installed by `make install` |
| `typing_tools.py`, `ui_indicator.py` | — | — | **Deleted** (replaced by `ibus_engine.py` and `app.py` + `window.py`) |

## 4. Runtime Interaction & Critical Flows

**Start dictation** (window button, extension toggle, shortcut or `gapplication action`):
1. The app's `start` action runs `engine.activate()`. It records the current input source, then switches to the Nerd-Dock engine. If that fails, the app shows the error and does not start (STORY-NDOCK-1 AC4).
2. `stream.start()` opens `parec` and the WebSocket.
3. The poll sees `RECORDING`. It updates the `state` action, the window, the notification and the background status. The extension icon follows from the `state` change.

**A word arrives:** the `StreamingSTT` receiver thread calls `type_text(word)`. The app schedules `engine.commit(word + " ")` with `GLib.idle_add`, because IBus calls stay on the main thread. The engine calls `commit_text` and the focused field receives the text.

**A key is pressed while the engine is active:** IBus calls `do_process_key_event`. The engine returns `False` (not handled), so the key reaches the app exactly as before (STORY-NDOCK-1 AC2). Keys are never logged or stored.

**Stop or cancel:** `stream.stop()` (flushes the last words) or `stream.cancel()`. When the poll sees `STOPPED`, `engine.restore()` reactivates the recorded input source, and the app releases `hold()`.

**Extension toggle while the app is not running:** the extension launches the app through its desktop id with a `toggle` activation. If no `state` arrives within 5 s, the toggle returns to off (STORY-NDOCK-3 AC4).

## 5. Interface & Contract Specifications

- **App id and bus name:** `io.github.drusifer.NerdDock`; object path `/io/github/drusifer/NerdDock`.
- **Actions** (`org.gtk.Actions`, also `gapplication action io.github.drusifer.NerdDock <name>`):
  - `start`, `pause`, `resume`, `stop`, `cancel`, `toggle`, `quit`. These take no parameter. Each is enabled only in valid states; `toggle` and `quit` are always enabled.
  - `state` is a stateful action, type `s`, with value `STOPPED`, `RECORDING`, `SUSPENDED` or `STOPPING`. It is read-only (activating it does nothing). This is the extension's contract (ADR-0004).
- **IBus engine:**
  - Component name `io.github.drusifer.NerdDock`, engine name `nerd-dock`, language `en`, layout `default`.
  - The component XML is installed by `make install`. The exact location (system or per-user), and runtime `register_component` versus `exec`, are decided by the Phase 1 spike.
- **Desktop file:** `io.github.drusifer.NerdDock.desktop`, with `DBusActivatable=true`, so Activities, launching from the extension, and notifications all resolve the app.
- **No command-line options** (removed earlier this week).

## 6. Cross-Cutting Concepts & Resilience

### Failure Modes & Error Handling
| Failure Mode | Trigger / Condition | System Behavior | User / Client Impact | Blast Radius |
|---|---|---|---|---|
| IBus unavailable or engine not selectable | `ibus-daemon` not running, or GNOME refuses the switch | `start` fails before the mic opens | Window and notification name the fix (add the input source, or `make install`) | None; nothing typed |
| Server unreachable | SUPERMAN down or off the LAN | Existing backoff retry in `StreamingSTT`, state stays `RECORDING` | Window shows the last error; notification on first failure | Dictation only |
| Key rejected | 401/403 | Existing: stop without retry | Error in window and notification; engine restored | Dictation only |
| Previous input source cannot be restored | Owner removed it meanwhile | Fall back to the first configured input source | Notification | Keyboard layout only |
| App crashes while engine active | Exception or kill | IBus engine disappears with the process; GNOME falls back to another source (spike confirms) | Possible layout change until reselected | Session input |
| Portal missing or denied | GNOME lacks GlobalShortcuts or Background for host apps; owner declines | Feature disabled and logged | Window explains how to enable the shortcut (STORY-NDOCK-4 AC3) | That feature only |
| Second launch | App already running | `GApplication` uniqueness: `activate` presents the existing window | One window | None |

### Security & Privacy
- **Trust and access boundaries:**
  - The engine sees every key event while active. It must pass events through without logging or storing them, and Switch will review this.
  - The app's actions are callable by any session-bus process. They can only start, stop or toggle dictation, which matches today's `toggle`.
  - Text committed by the engine comes only from the owner's server stream.
- **Sensitive data:**
  - The API key is read from `~/.config/pi-patch/stt.env` and never logged.
  - Transcripts are never logged; there's only a character count at debug level.
  - Notifications do not include transcript text.

## 7. Technical Stack & SDLC / Build Impact

- **Languages & runtime:** Python (OS interpreter, as before); **GJS (JavaScript) for the Shell extension, a new language**.
- **Core libraries & tools:**
  - PyGObject with GTK 4, libadwaita 1 and IBus 1.0 typelibs.
  - `websockets` and `msgpack` (unchanged).
  - `gnome-extensions` CLI to pack and enable the extension.
- **Build-environment check:** **Yes.** This adds:
  - a new language (GJS);
  - new OS packages (`gtk4`, `libadwaita`, IBus typelib, `gnome-shell` extension tooling);
  - removed OS packages (`libayatana-appindicator-gtk3`, `ydotool`);
  - new install targets (desktop file, IBus component, `extension-install`).

  Mouse must schedule **Tank Phase 0** (`*devops sdlc`).
- All Python dependency changes follow `docs/SDLC.md` routine class.

## 8. Architectural Decisions (ADRs) & Technical Debt

### Decision Records (`docs/DECISIONS.md`)
* `ADR-0001`: Commit text through an IBus input-method engine (not `ydotool` or the RemoteDesktop portal).
* `ADR-0002`: Install on the host; no Flatpak, because an IBus engine must register with host IBus.
* `ADR-0003`: Replace the AppIndicator tray with a libadwaita window plus a GNOME Shell extension.
* `ADR-0004`: The app↔extension contract is the standard `org.gtk.Actions` interface with a stateful `state` action; no custom D-Bus interface.

### Acknowledged Technical Debt & Trade-offs
* **Chromium/Electron:** these apps on native Wayland do not receive input-method text unless started with `--enable-wayland-ime`. Accepted (owner assumption); documented in the user guide.
* **Extension maintenance:** the extension is tied to `shell-version` 51 and needs a version bump with each GNOME release. Accepted; one-line change.
* **Spike-dependent parts:** engine registration location, automatic input-source switching, and Background status for host apps are unverified until Phase 1. Phase 2 onwards may be adjusted by the spike report.

---

## Amendments after the Phase 1 spike (Morpheus, 2026-11-28)

- The engine is registered at runtime (`register_component`). There is no component XML file and no `data/` entry for it.
- `dictation.py` is added: it pairs a stream with the input method (activate before the microphone opens; restore once the last words are in). `ibus_restore.py` is added: it restores the previous engine after Nerd-Dock disconnects.
- Known limit: if Nerd-Dock crashes while its engine is active, IBus is left with no engine until the owner switches input source (Super+Space) or logs in again.
- Phase 3 (2026-11-28): the action contract lives in `actions.py`, separate from `app.py`. The app stays running until **Quit** (not only while dictation is live), so the existing `gapplication action ... toggle` shortcut reaches it when stopped. `DBusActivatable` is deferred to Phase 5, which needs launch-on-demand.
- The 2026-11-27 commits (outside the sprint) established that `toggle` starts, pauses and resumes, and never stops. STORY-NDOCK-3 AC2 and STORY-NDOCK-4 AC2 follow that.
- STORY-NDOCK-2 AC5 is only partly met: a rejected key returns to Stopped, but an unreachable server keeps retrying while Listening and shows the reason in the window. Owner to decide whether that is acceptable.
- 2026-11-28, owner: Nerd-Dock **replaces Speed of Sound**. D-Bus activation moved forward from Phase 5 so Super+Z works when Nerd-Dock is not running. At the owner's request, `make install` now binds Super+Z and removes the old entry (`shortcut.py`); done on this machine 2026-11-28, before the voice check.
- 2026-11-28, owner ("KISS"): two states only, mic on and mic off (ADR-0005). Pause, Resume, Cancel and the `state` action are removed. This replaces the control lists in STORY-NDOCK-2 AC2 and STORY-NDOCK-3 and the paused status in STORY-NDOCK-5. Phases 4 and 5 are not scheduled: Super+Z is installed by `make install` instead of the portal shortcut.

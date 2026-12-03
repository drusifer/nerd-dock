# Decisions

Architecture decision records for Nerd-Dock, newest last. Recorded by Oracle; decided by Morpheus with the owner.

## ADR-0001: Commit dictated text through an IBus input-method engine

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** On Wayland an app cannot send keystrokes to other apps. Today Nerd-Dock uses `ydotool`, which needs `/dev/uinput` and a root-like daemon. The RemoteDesktop portal can inject keystrokes, but it is a remote-control mechanism and still fakes key presses.

**Decision.** Nerd-Dock registers an IBus engine and commits recognised words with `commit_text`. Key events pass through untouched.

**Alternatives.**
- `ydotool`: works everywhere, but needs raw device access.
- RemoteDesktop portal: sanctioned, but it fakes keys, depends on keyboard layout, and shows a remote-control prompt.

**Consequences.**
- No device access is needed, and text arrives as text.
- Chromium and Electron apps on native Wayland need `--enable-wayland-ime`.
- The engine sees key events, so it must never log them.

## ADR-0002: Host install, no Flatpak

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** The Flatpak sandbox exposes only IBus's client side (`CreateInputContext`, via `org.freedesktop.portal.ibus`), so an engine cannot register from inside it.

**Decision.** Nerd-Dock stays a host install (`make install` via pipx), with its desktop file and IBus component installed alongside.

**Alternatives.**
- Flatpak with a separate host engine: two installs, with D-Bus plumbing between them.
- Flatpak with host-bus access: unverified, and it weakens the sandbox.

**Consequences.** One install, but no sandbox and no Flathub distribution.

## ADR-0003: Window plus Shell extension instead of the AppIndicator tray

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** GNOME's Status Icon Migration guidelines say status icons "should be avoided" and that all functionality should be reachable from the app's windows. A top-bar icon is possible only from GNOME Shell code.

**Decision.** Nerd-Dock uses:
- a libadwaita window for all controls;
- `GApplication` notifications;
- portal shortcut and background status;
- a small Quick Settings extension for the live-microphone icon and toggle.

AppIndicator is removed.

**Alternatives.**
- Keep AppIndicator: depends on a third-party extension and a deprecated library.
- App only, with no icon: no always-visible microphone state.

**Consequences.** There is a GJS component to maintain per GNOME release.

## ADR-0004: `org.gtk.Actions` as the app↔extension contract

*   **Status**: Accepted
*   **Deciders**: Morpheus
*   **Date**: 2026-11-28

**Context.** The extension must read the dictation state and toggle it.

**Decision.** The app exports its `GApplication` actions, including a stateful `state` action (type `s`). The extension uses `org.gtk.Actions` (`DescribeAll`, `Changed`, `Activate`) on `io.github.drusifer.NerdDock`.

**Alternatives.** A custom D-Bus interface: more code, and duplicates what `GApplication` already exports.

**Consequences.**
- No new interface to define or version.
- `gapplication action` keeps working for scripts and GNOME custom shortcuts.

## ADR-0005: Two states, and a server connection only while the mic is on

*   **Status**: Accepted
*   **Deciders**: Owner
*   **Date**: 2026-11-28

**Context.** Pause left the mic open and held a server slot (`batch_size` 2). The server drops a connection after 120 s without audio. Reconnecting measured about 20 ms (65 ms to first processing).

**Decision.** Super+Z opens and closes the mic; there is no pause, resume or cancel. Each mic-on makes its own connection, closed after the last words arrive. Nerd-Dock itself keeps running until Quit.

**Alternatives.** Hold one connection while running, with a keep-alive frame each minute: more state for a saving too small to notice.

**Consequences.** The mic indicator is off whenever Nerd-Dock is not listening, and no slot is held. This supersedes the `state` action contract of ADR-0004: the only actions are `toggle` and `quit`.

## ADR-0006: Hold to talk through the GlobalShortcuts portal

*   **Status**: Accepted
*   **Deciders**: Owner
*   **Date**: 2026-12-02

**Context.** A GNOME custom keybinding only reports the press. The portal reports `Activated` and `Deactivated` for Super+Z (checked on the owner's machine), re-sending `Activated` on key repeat, and only while the custom keybinding no longer holds the key.

**Decision.** Toggle mode is unchanged. Hold mode clears the custom keybinding, binds Super+Z through the portal, and restores the keybinding on quit. `toggle` can then only turn the mic off.

**Alternatives.** The portal for both modes: Super+Z could no longer start Nerd-Dock.

**Consequences.** In hold mode Super+Z does not start Nerd-Dock, so an autostart entry starts it at login. After an unclean exit the key stays unbound until Nerd-Dock is opened. This adds a third action to ADR-0005's list.

## ADR-0007: Visible native preview followed by optional after-stop cleanup

* **Status:** Accepted for implementation; runtime feasibility and acceptance pending
* **Deciders:** Owner (behavior and Gemini/agy preference), Morpheus (boundaries)
* **Date:** 2026-12-02

**Context.** The owner wants words visible while speaking, then proper grammar
when stopping, with a separate Cleanup switch. Buffering invisible text until
cleanup finishes would violate that feedback requirement. The first design tried
to rewrite committed words from cached IBus surrounding-text evidence. A real
Gtk.Entry probe demonstrated cursor movement without refreshing that evidence;
SEC-004 blocks using it to authorize deletion.

**Decision (revised after runtime evidence).** Cleanup-off keeps immediate live
commits. Cleanup-on uses native visible IBus preedit, owned by the input method,
while words arrive. Snapshot preference per session, wait for final transcription
flush and call Gemini through a bounded isolated `agy` adapter. Replace the owned
preview with one corrected commit; do not delete or rewrite committed document
text. Focus/user interaction, new session, failure and quit finalize the original
preview once and invalidate later corrected delivery. The window explains preview
versus immediate-commit timing. Recovery offers cleaned text explicitly if its
preview was already finalized. CLI tool restrictions and retention behavior must
be tested, not inferred from a prompt.

**Alternatives.** Invisible buffering then insertion: rejected because live words
must remain visible. Blind backspace/delete replay: cannot prove which text it
destroys. Cached surrounding-text guarded deletion: rejected by real-client
SEC-004 evidence. Visible native preedit: selected because it preserves visible
feedback and avoids destructive application-text guesses; real GTK focus/error
behavior still requires acceptance evidence.

**Consequences.** Cleanup-on words may appear with the toolkit's composition
decoration until committed after stopping. The input method owns that preview,
so unrelated committed text is never deleted. Native preedit support is client
dependent and must be documented. New sessions remain responsive; stale results
cannot commit into another field. No transcript is sent as a shell argument or
written by Nerd-Dock to history. External CLI/service data handling and failed-
request/crash local-record residue are disclosed; no zero-retention claim is made.

**Verification.** Synthetic `agy` model/permission/storage probe; deterministic
session/failure tests; actual GTK native preview followed by corrected/original
commit, preserving prefix/suffix; focus/new-session/quit/error exactly-once tests;
no native delete path; full existing quality gates. SEC-004 remains open until
that removal and real-client behavior are reviewed.

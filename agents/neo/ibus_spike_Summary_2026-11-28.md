# Spike: IBus engine and portals on GNOME 51 (Sprint 1, Phase 1)

*   **Owner**: Neo
*   **Date**: 2026-11-28
*   **Status**: Partly answered. The interactive checks (section 3) need the owner at the desktop.
*   **Environment**: Fedora 45 Silverblue host; GNOME Shell 51.1; IBus 1.5.35 (`ibus-daemon --panel disable`, started by GNOME Shell); GTK 4.24.1; libadwaita 1.10.0; input sources `[('xkb', 'us')]`.
*   **Scripts**: `ibus_spike.py`, `ibus_spike2.py` (automated) and `ibus_commit_test.py` (interactive), in the session scratchpad.

## 1. Answered from documentation

| Question | Answer | Source |
|---|---|---|
| Where IBus reads component XML | `/usr/share/ibus/component`, plus directories in `IBUS_COMPONENT_PATH` (colon-separated) | `man ibus-daemon` |
| Runtime registration | `IBus.Bus.register_component(component)` with an `IBus.Component` + `IBus.EngineDesc` and an `IBus.Factory` on the bus connection | ibus.github.io IBusBus, IBusComponent, IBusFactory |
| Key handling | `process_key_event` returns "TRUE for successfully process the key; FALSE otherwise" | ibus.github.io IBusEngine |
| Committing text | `commit_text`: "Commit output of input method to IBus client." | ibus.github.io IBusEngine |
| Can an app switch GNOME's input source via settings? | **No.** `org.gnome.desktop.input-sources current` is "deprecated and ignored". `sources` entries are `('xkb', layout)` or `('ibus', engine-name)`. | `gsettings describe` |
| Owner's switcher | Super+Space / Shift+Super+Space; the top bar shows a short identifier for the current source | help.gnome.org keyboard-layouts |

## 2. Verified on this machine (automated, no text committed)

| Check | Result |
|---|---|
| `register_component` at runtime | **Works** (`True`) |
| Runtime-registered engine listed by the daemon (`list_engines`) | **No.** So it will not appear in Settings → Input Sources. Only an installed component XML would. |
| `set_global_engine` to the runtime engine | **Works**, and GNOME Shell did not revert it within 1 s |
| Switch back to `xkb:us::eng` while still connected | **Works** (held for 2 s) |
| State after the registering process exits | **IBus is left with no global engine** ("No engine is set"), even though we switched back first. Restoring `xkb:us::eng` with `ibus engine` fixes it. The owner was restored both times. |
| GlobalShortcuts portal | Present, version 2 |
| Background portal | Present, version 2 |
| Host app Registry (`org.freedesktop.host.portal.Registry`) | Present, so host apps can identify themselves to portals |

## 3. Needs the owner (interactive)

Run `python3 <scratchpad>/ibus_commit_test.py`, then click into each target within 5 s. Record:
- [ ] Text arrives in gedit — **no result reported; deferred to Phase 2 UAT**
- [ ] Text arrives in a terminal (Ptyxis or GNOME Terminal) — **no result reported; deferred to Phase 2 UAT**
- [ ] Text arrives in a Flatpak app — **no result reported; deferred to Phase 2 UAT**
- [ ] Text arrives in VS Code, native Wayland (expected: only with `--enable-wayland-ime`) — **no result reported; deferred to Phase 2 UAT**
- [x] **Text arrives in an Electron app on native Wayland without `--enable-wayland-ime`.** T3 Code (Electron `app.asar`, `--ozone-platform=wayland`, no IME flag) received "hello from nerd dock", confirmed by the owner on 2026-11-28. This contradicts the older reports, and fits Chromium making text-input-v3 the default. VS Code may differ by Electron version; still to check.
- [x] Top-bar input-source indicator: **not shown on the owner's setup.** GNOME displays it only with two or more input sources, and the owner has one (`[('xkb', 'us')]`). It is relevant only if a second layout is added.
- [x] Physical typing still works while the engine is active (owner, 2026-11-28)
- [x] Physical typing works after the run (owner, 2026-11-28)

The Background-apps listing for a host app and the GlobalShortcuts approval prompt both involve GNOME dialogs. They are verified during Phase 4 UAT, not here.

## 4. Implications for the architecture (for Morpheus)

1. **Registration:** runtime registration is enough for typing, because Nerd-Dock switches to its engine itself. Settings → Input Sources visibility (STORY-NDOCK-7 AC1) would need an installed component XML plus `IBUS_COMPONENT_PATH` in the session environment (for example `~/.config/environment.d/`), since `/usr` is read-only on Silverblue. **Recommendation:** drop the Settings-visibility criterion. The owner never needs to add the source by hand.
2. **Restore on exit:** IBus loses its global engine when Nerd-Dock's connection closes. The app must restore the previous engine on stop, and is long-lived, so normally this only happens at quit or crash. **Recommendation:** on quit, restore, then re-set the previous engine once more from a short-lived `ibus engine <name>` child process after disconnecting, as `ibus_commit_test.py` does. A crash leaves "no engine" until the owner presses Super+Space; record that as a known limit.
3. **Background and shortcuts:** both portals exist at version 2, and the host Registry exists, so STORY-NDOCK-4 and STORY-NDOCK-5 stay in scope pending Phase 4 UAT.

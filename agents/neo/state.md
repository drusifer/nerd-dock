# Neo state

## Context
- 2026-12-02: hold-to-talk shipped (ADR-0006): `talk_mode.py`, `portal_shortcut.py`, `hold-to-talk` action, window switch, autostart while in hold mode.
- The portal delivers Activated/Deactivated for Super+Z only while the custom keybinding is cleared; key repeat re-sends Activated.

## Current Task
Done: b3bdf76 on `feat/hold-to-talk`, installed with `make install`. Not pushed, not merged, version not bumped.

## Next Steps
Unverified: start at login after a real re-login. Follow-ups (Morpheus):
- `make install` while a hold-mode app runs gives Super+Z back to GNOME until the app restarts: quit first.
- Key released before the server connects: captured audio is not sent (`stt_stream.py`).

# Architecture

| Module | Role |
|---|---|
| `main.py` | Entry point: logging and wiring |
| `app.py` | `Adw.Application`: one instance, notifications, timer, signals |
| `actions.py` | The `toggle` and `hold-to-talk` D-Bus actions |
| `talk_mode.py` | Toggle or hold: saved choice, who owns Super+Z, start at login |
| `portal_shortcut.py` | GlobalShortcuts portal: Super+Z press and release |
| `shortcut.py` | Install step: binds Super+Z to `toggle` |
| `window.py` | The window: mic on or off, a switch, Quit |
| `stt_stream.py` | Server address and key; one stream: microphone capture, WebSocket protocol, flush |
| `dictation.py` | The mic switch: a new stream per mic-on; input method activated before, restored after |
| `ibus_engine.py` | IBus input method: activate, commit words, restore. Passes keys through |
| `ibus_restore.py` | Short-lived helper that sets the previous engine after Nerd-Dock exits |

## State

The user sees two states: mic on and mic off. `Dictation.mic_on` is the truth; the app polls
it every 250 ms on the GTK thread, so a stream that gives up (key rejected) shows up without
cross-thread calls.

A `StreamingSTT` is one mic-on period with its own server connection: `RECORDING`, then
`STOPPING` (mic closed, last words arriving), then `STOPPED`. Connecting takes about 20 ms on
the LAN, so nothing is held open while the mic is off.

## Threads

Each stream has one thread that connects, streams, and reconnects with backoff, and one per
connection that receives words. Stop closes the mic, sends trailing silence and a `Marker`,
then waits for the server to echo it (about 2 s).

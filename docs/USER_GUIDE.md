# Nerd-Dock user guide

## Start

```bash
nerd-dock
```

It takes no options. It connects to `http://superman.lan:8001`, reads the key from the
`STT_API_KEY=...` line in `~/.config/pi-patch/stt.env`, and enters words through an IBus input method that it switches on while you dictate and
switches off afterwards. There is nothing to add in Settings.

## Using it

Click into a text field, press **Super+Z** and speak. Press **Super+Z** again to turn the mic
off; the last words arrive within a couple of seconds. If Nerd-Dock is not running, the first
press starts it in the background and turns the mic on.

| State | What it means |
|---|---|
| Mic on | The mic is open and connected to the server; words appear as you speak |
| Mic off | The mic is closed and there is no connection |

Nerd-Dock stays running until you quit it. Open **Nerd-Dock** from Activities to see the
state, switch the mic with a button, or **Quit**. Notifications report each change and error.

## Keyboard shortcut

`make install` binds **Super+Z** (`make install-shortcut` does only that). Any other custom
shortcut on Super+Z is removed; its name and command are printed first. The shortcut runs:

```bash
gapplication action io.github.drusifer.NerdDock toggle
```

Hold-to-talk is not offered: while a modifier key is held, entered words would act as shortcuts.

## Troubleshooting

- "rejected the API key": the key does not match the server's.
- Listening but no words: check the server is reachable and look at the log. A lost connection is retried with a growing delay.
- Words recognised but nothing appears: click into the text field first. IBus must be running
  (it is by default on GNOME).
- Typing in another layout or language stops working after Nerd-Dock crashed: press Super+Space.

# SaySo

A GNOME app for live dictation. It streams your microphone to a Kyutai speech-to-text
server and enters each word into the focused text field while you talk.

**You need your own server:** a Kyutai `moshi-server`
([delayed-streams-modeling](https://github.com/kyutai-labs/delayed-streams-modeling)),
its address and an API key it accepts. SaySo has no built-in server.

## Install (Fedora, GNOME)

1. System packages:

   ```bash
   sudo dnf install python3-gobject gtk4 libadwaita ibus-libs pulseaudio-utils pipx
   ```

2. SaySo. It uses the system's GTK bindings, so the flag is required:

   ```bash
   pipx install sayso --system-site-packages
   pipx ensurepath   # then open a new terminal, if `sayso` is not found
   ```

3. Your server. Enter it under **Settings** in the app, or put it in
   `~/.config/sayso/stt.env` (`chmod 600` it):

   ```bash
   STT_SERVER_URL=https://stt.example.org:8001
   STT_API_KEY=your-key
   ```

   Over `http://` neither the key nor your audio is encrypted; use it only on a network
   you trust.

4. Desktop entry and shortcut:

   ```bash
   sayso setup
   ```

   It installs the desktop entry, icon and D-Bus service for your `sayso` command and
   binds **Super+Z**. Any other custom shortcut on Super+Z is replaced.

## Use

Click into a text field, press Super+Z and speak; press it again to stop. `sayso` opens
the window. Words are entered through SaySo's own IBus input method, which it switches on
while you dictate and switches off afterwards. See the
[user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md).

## Upgrading from Nerd-Dock

SaySo is the new name of Nerd-Dock. Quit Nerd-Dock, install SaySo as above, then:

```bash
sayso setup
pipx uninstall nerd-dock
```

`sayso setup` removes the old desktop entry, icon and D-Bus service and moves Super+Z to
SaySo. Your settings are copied from `~/.config/nerd-dock` to `~/.config/sayso`; the old
folder is left as it was. See the
[user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#upgrading-from-nerd-dock).

## Optional cleanup

The window has separate **Hold to talk** and **Cleanup** switches. Cleanup starts
off and remembers your choice. When enabled, words appear as a live inline preview
while you speak; after stopping, the chosen **Cleanup model** cleans up what you said
(or, if the dictation starts with the standalone word `prompt`, evaluates the rest as a
prompt) and the result is inserted once. Text already in the document is not deleted.
Start with `fix` and say `fix OLD to NEW`: SaySo finds the words closest to OLD in
your text and gives you a corrected copy to paste. No model is asked for a `fix`.
Applications that cannot show the preview keep ordinary raw dictation, with explicit
copying of the cleaned result or answer from the window.

| Cleanup model | Needs |
|---|---|
| Codex (default) | signed-in `codex` CLI |
| Claude | signed-in `claude` CLI |
| Gemini | signed-in Antigravity CLI (`agy`) |
| Inkling | `TINKER_API_KEY` in `~/.config/sayso/tinker.env` |
| Best (Jev) | the checked models, plus `TYPESAFE_API_KEY` in `~/.config/sayso/typesafe.env` |
| First | the checked models |

**Best (Jev)** runs the checked models and lets TypeSafe's Jev pick the answer;
**First** uses whichever good answer comes back first.

**Where your text goes.** With Cleanup on, your transcript, your names list and (in
cleanup mode only — never for a prompt, and a `fix` sends nothing) any text box context go to the model providers
in use: the chosen model; every checked model with **Best (Jev)**, **First** or
**Compare models**. **Best (Jev)** also sends those and the candidate answers to
TypeSafe. See the [user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#cleanup) for setup, controls,
[prompt commands](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#prompt-command),
[`fix`](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#fix-command) and
[text handling](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#text-handling).

Desktop sounds mark connection open, connection close, applied cleanup and failure.
From a source checkout, use `make run` to stop the previous background instance, install current source and
open the updated window. Reinstalling files alone does not refresh an already running
process.

## Develop

```bash
git clone https://github.com/drusifer/sayso.git
cd sayso
make install-system-deps   # OS packages (sudo, once)
make install               # pipx install from source, then sayso setup
```

`make test`, `make lint`, `make format`. The tests need the system `gi` bindings but no display.

Release notes: [v0.7.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.7.0.md), [v0.6.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.6.0.md), [v0.5.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.5.0.md), [v0.4.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.4.0.md).

Licensed under [GPL-3.0](https://github.com/drusifer/sayso/blob/main/LICENSE) (GPL-3.0-only).

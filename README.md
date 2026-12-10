# Nerd-Dock

A GNOME app for live dictation. It streams your microphone to a Kyutai speech-to-text server (`moshi-server`) and enters each word into the focused text field while you talk.

It needs a server: see `cluster/docs/stt-superman-setup.md` in the pi-patch repo.

## Install (Fedora)

```bash
make install-system-deps   # OS packages (sudo, once)
make install               # pipx install, with git hooks
```

## Run

Put the key in `~/.config/pi-patch/stt.env` as `STT_API_KEY=...`, then:

```bash
nerd-dock
```

It connects to SUPERMAN (`http://superman.pi-patch.lan:8001`) and enters the words into the focused text field through its own IBus input method, which it switches on while you dictate and switches off afterwards. Press Super+Z to turn the mic on and off. See `docs/USER_GUIDE.md`.

## Optional cleanup

The window has separate **Hold to talk** and **Cleanup** switches. Cleanup starts
off and remembers your choice. When enabled, words appear as a live inline preview
while you speak; after stopping, the chosen **Cleanup model** cleans up what you said
(or, if the dictation starts with the standalone word `prompt`, evaluates the rest as a
prompt) and the result is inserted once. Text already in the document is not deleted.
Start with `fix` and say `fix OLD to NEW`: Nerd-Dock finds the words closest to OLD in
your text and gives you a corrected copy to paste. No model is asked for a `fix`.
Applications that cannot show the preview keep ordinary raw dictation, with explicit
copying of the cleaned result or answer from the window.

| Cleanup model | Needs |
|---|---|
| Codex (default) | signed-in `codex` CLI |
| Claude | signed-in `claude` CLI |
| Gemini | signed-in Antigravity CLI (`agy`) |
| Inkling | `TINKER_API_KEY` in `~/.config/nerd-dock/tinker.env` |
| Best (Jev) | the checked models, plus `TYPESAFE_API_KEY` in `~/.config/nerd-dock/typesafe.env` |
| First | the checked models |

**Best (Jev)** runs the checked models and lets TypeSafe's Jev pick the answer;
**First** uses whichever good answer comes back first.

**Where your text goes.** With Cleanup on, your transcript, your names list and (in
cleanup mode only — never for a prompt, and a `fix` sends nothing) any text box context go to the model providers
in use: the chosen model; every checked model with **Best (Jev)**, **First** or
**Compare models**. **Best (Jev)** also sends those and the candidate answers to
TypeSafe. See the [user guide](docs/USER_GUIDE.md#cleanup) for setup, controls,
[prompt commands](docs/USER_GUIDE.md#prompt-command),
[`fix`](docs/USER_GUIDE.md#fix-command) and
[text handling](docs/USER_GUIDE.md#text-handling).

Desktop sounds mark connection open, connection close, applied cleanup and failure.
Use `make run` to stop the previous background instance, install current source and
open the updated window. Reinstalling files alone does not refresh an already running
process.

## Develop

`make test`, `make lint`, `make format`. The tests need the system `gi` bindings but no display.

Release notes: [v0.6.0](docs/releases/0.6.0.md), [v0.5.0](docs/releases/0.5.0.md), [v0.4.0](docs/releases/0.4.0.md).

MIT License.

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

It connects to SUPERMAN (`http://superman.lan:8001`) and enters the words into the focused text field through its own IBus input method, which it switches on while you dictate and switches off afterwards. Press Super+Z to turn the mic on and off. See `docs/USER_GUIDE.md`.

## Optional cleanup

The window has separate **Hold to talk** and **Cleanup** switches. Cleanup starts
off and remembers your choice. When enabled, words appear as a live inline preview
while you speak; after stopping, the selected model (Codex by default, or Claude, Gemini or Inkling) adds professional polish and the edited text
is inserted once. Text already in the document is not deleted. Applications that
cannot show the preview keep ordinary raw dictation, with explicit copying of the
cleaned result from the window.

Cleanup uses your signed-in Antigravity CLI (`agy` 1.5.22), with
`gemini-4-hydrogen-low` selected from short latency probes. The process stays warm
between cleanups, with a fresh conversation for each passage. Distinct desktop sounds
mark connection open, connection close and applied cleanup. It sends the transcript
to Gemini. See the [user guide](docs/USER_GUIDE.md#cleanup) for setup, timing and
CLI record-retention limits. Use `make run` to stop the previous background
instance, install current source and open the updated window. Reinstalling files
alone does not refresh an already running process.

## Develop

`make test`, `make lint`, `make format`. The tests need the system `gi` bindings but no display.

Release notes: [v0.4.0](docs/releases/0.4.0.md).

MIT License.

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

## Develop

`make test`, `make lint`, `make format`. The tests need the system `gi` bindings but no display.

MIT License.

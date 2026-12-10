# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

SaySo (formerly Nerd-Dock) is a GNOME app (GTK 4 + libadwaita) for live dictation: it streams the microphone to a Kyutai `moshi-server` and enters the words into the focused text field through IBus. Streaming is the only mode. Target platform is Fedora (Silverblue/toolbox); system deps are installed with `dnf`, not apt.

## Commands

Always use `make` (see `make help`):

- `make install-system-deps` — `sudo dnf install` of the OS packages
- `make setup` — creates `venv/` with `--system-site-packages` (required so the venv sees the system `gi` bindings) and installs `.[dev]`
- `make run` — run the app (no options; server and key from `~/.config/sayso/stt.env`, words entered through an IBus input method); `make install` — pipx install, then `sayso setup`
- `make test` — pytest with coverage. Single test: `PYTHONPATH=. venv/bin/python3 -m pytest tests/test_stt_stream.py::TestStream`
- `make lint` — ruff check + format check, radon, vulture, bandit, pylint duplicate-code (all must pass); `make format` auto-fixes

## Architecture

See `docs/ARCH.md`. `StreamingSTT.state` is the single source of truth; the app polls it on the GTK thread. Tests use a fake server and microphone (`tests/fakes.py`) and mocked IBus objects; they need `gi` installed but no display.

## Multi-agent workflow

`AGENTS.md` defines the "Bob Protocol" personas (state files under `agents/<persona>.docs/`, coordination via `make chat MSG=... PERSONA=...` into `agents/CHAT.md`). Follow it when invoked as a persona.

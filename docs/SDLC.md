# Nerd-Dock — SDLC

How this project is built, tested, changed and released — the source of truth for change
management across the whole project. **Owned by Tank**; to change anything here,
ask `@Tank *devops sdlc <what and why>` — the mechanism and this document change together.

## 1. Toolchain

| | Python (app) | GJS / JavaScript (Shell extension, from Sprint 1 Phase 5) |
|---|---|---|
| Runtime version | OS interpreter (`python3`, `requires-python >=3.10` in `pyproject.toml`); not pinned in mise (see section 9) | GJS bundled with `gnome-shell` 51; `shell-version` in the extension's `metadata.json` |
| Manifest | `pyproject.toml` | `extension/nerd-dock@drusifer.github.io/metadata.json` |
| Lockfile | None — dev tools and `websockets` use lower bounds; the app is installed via pipx on user machines | None — no third-party JavaScript dependencies |
| Package manager | `pip` in a venv created with `--system-site-packages` | None; installed with `gnome-extensions` |
| Local environment | `venv/` (gitignored) | `~/.local/share/gnome-shell/extensions/` (installed copy) |

Other required tools: `task` 3 and `gitleaks` 8 — pinned in `mise.toml`, installed by `mise install`.
OS packages (not installable by mise): `python3-gobject gtk4 libadwaita ibus-libs pulseaudio-utils
git curl pipx` — installed by `make install-system-deps`.
`make` itself must already be present (`sudo dnf install make`).

### Optional cleanup runtime

Cleanup mode additionally uses the owner's installed and authenticated
**Antigravity CLI (`agy`)**. It is not a Python dependency and is not installed by
`setup`, `install-tools` or Nerd-Dock. Ordinary dictation works without it.
The integration was checked against **agy 1.5.22** (`agy --version`), using its
ACP server protocol and fresh session/model configuration controls. `agy models`
discovers models available to the owner's account. A newer binary must be checked
against the adapter's real-binary contract before claiming compatibility.

Authenticate using the owner's normal CLI setup outside the repository; never
copy authentication files or reuse the STT API key. Cleanup sends completed
dictation text to the configured Gemini service. When Cleanup is enabled, one
background `agy acp` process is prepared with an empty session; each passage gets
a fresh session, not a continued conversation. The completed result is delivered
before background session close/next-session preparation. After 32 sessions the
server is retired and replaced to bound its session records and caches.

CLI state lives in an owned mode-0700 temporary `~/.gemini/nerd-dock-cleanup-*`
namespace. Session records can remain there while the process is warm. Retirement
and Quit kill/reap the owned process group and remove only that namespace,
best effort; crashes or failed removal can leave it behind. Other CLI history,
settings and credentials are untouched. Google service-side retention is outside
Nerd-Dock's control; Nerd-Dock writes no transcript history. No additional Python
dependency or build target is needed. Click playback uses optional
`paplay` (from existing pulseaudio-utils) and GNOME's installed click sound; missing/broken playback leaves
dictation functional. See the user guide and actual warm-ACP probe evidence.

Source acceptance uses isolated synthetic GTK/IBus fields and the existing test
target. It does not require reinstalling/restarting the owner's running app;
`run` and `install` still perform installation and remain release actions.

## 2. Setup

From a clean checkout:

```sh
make bootstrap            # OS packages (sudo), then mise + task + gitleaks
make setup
make test
```

`make bootstrap` runs `install-system-deps` then `install-tools`; either can be run alone.
`install-tools` runs the official installer from <https://mise.run> if `mise` is missing.
Tests run without a display; running the app needs a desktop session.

## 3. Make targets

The Makefile is a forwarding shim to `Taskfile.yml`; agents run `bobp make <target>`.
`ARGS="..."` is passed through to `test` (for example `make test ARGS="-k stream"`).

| Target | Runs | Notes |
|---|---|---|
| `bootstrap` | `install-system-deps` then `install-tools` | Makefile; one-time setup |
| `install-tools` | installs mise if missing, then `mise trust` / `install` / `reshim` | Makefile; user-level, no sudo |
| `install-system-deps` | `sudo dnf install ...` | In the Makefile, not Task: must work before `task` exists. Only target using sudo |
| `setup` | venv + `pip install -e .[dev]` | checksum-cached on `pyproject.toml` |
| `install` | `pipx install . --system-site-packages --force`, plus hooks, desktop file, icon and D-Bus service | fails fast if `gi` / GTK 4 / libadwaita / IBus are missing |
| `install-shortcut` | binds Super+Z to the `toggle` action | called by `install` |
| `install-hooks` | sets `core.hooksPath` to `.githooks` | gitleaks pre-commit |
| `run` | `setup`, stop existing app owner, `install`, then `python -m nerd_dock.main` | ordered restart; the app takes no options |
| `test` | pytest with coverage | `ARGS` passes through |
| `lint` | ruff, radon, vulture, bandit, pylint duplicate-code | all must pass |
| `format` | ruff format + fix | |
| `security-scan` | gitleaks git-aware scan | |
| `clean` / `distclean` | remove caches and builds / also `venv/` | |
| `help` | lists tasks | |

Standard targets deliberately absent: `build` — the package is installed with pipx from source and
no artifact is published.

`run` must stop the existing D-Bus owner before installation. GApplication is a
single-instance application: installing new files and starting a second process
otherwise presents the old running window, including its old controls. After
`setup`, `nerd_dock.restart` asks only an already-running owner to quit without
activating an absent app, then waits up to five seconds for its bus name to be
released. Failure aborts `run` before installation; it never kills a process.
Only after release does `run` install current source and start the new window.
Stopping first also lets hold-to-talk restore its shortcut before `install`
rebinds it. Keep `install` in sequential commands rather than a parallel dependency.

## 4. Dependencies

- **Add:** edit `[project].dependencies` (runtime) or `[project.optional-dependencies].dev` in `pyproject.toml`, then `make setup`.
- **Upgrade / remove:** edit the bound, run `make setup`; the venv is rebuilt by `make distclean && make setup` when in doubt.
- **Dev-only tools:** `[project.optional-dependencies].dev`.
- **Commit afterwards:** `pyproject.toml`.
- **Who:** Neo adds and bumps dependencies. A new package manager, language, runtime pin or OS package is a mechanism change — Tank's.

## 5. Quality gates

| Gate | Target | Required before |
|---|---|---|
| Tests | `make test` | every handoff to Trin; sprint close |
| Static analysis | `make lint` | every handoff to Trin; sprint close |
| Secret scan | `make security-scan` | sprint close; staged changes on every commit (hook) |

## 6. Change management

Where another document, skill or habit disagrees with this one, this one wins — report it to Tank.

### Change classes

| Class | Examples | Proposed by | Approved by | Must pass | Recorded in |
|---|---|---|---|---|---|
| Routine | feature, fix, refactor, docs, dependency per section 4 | anyone / Cypher story | Morpheus review | section 5 gates | `agents/CHAT.md`, commit |
| Mechanism | toolchain, `Taskfile.yml`, `Makefile`, gates, this document | anyone, via `@Tank *devops sdlc` | Tank + user | from-clean rebuild + section 5 | this file, `agents/CHAT.md` |
| Release / deploy | version bump in `pyproject.toml`, new pipx install | user | user | section 5 | commit |
| Emergency | hotfix outside a sprint | user | user, may be after the fact | `make test` at minimum | `agents/CHAT.md`, reviewed at next sprint close |

### Flow

1. **Request** — user message or Cypher story in `agents/CHAT.md`.
2. **Branch** — work happens on `main` unless the user asks for a branch.
3. **Implement** — through `make` targets only; tests accompany behavior changes.
4. **Gate** — section 5 gates pass locally before handoff.
5. **Review** — Trin tests, Morpheus reviews; Switch reviews anything touching subprocess, sockets or secrets.
6. **Integrate** — agents commit and push only when the user asks.
7. **Record** — `agents/CHAT.md`, and `docs/` when behavior changes.

### Rules

- Never commit secrets, `venv/`, `.task/` or the STT API key (`~/.config/pi-patch/stt.env` stays outside the repo).
- **Rollback:** `git revert` the change; for the installed app, `make install` from the reverted tree.
- **Changing this document:** only Tank edits it; every edit updates the Last verified line.

## 7. Versioning and release

- **Version lives in:** `pyproject.toml` (`[project].version`).
- **Bumped:** by the user when releasing.
- **Artifact:** None — installed from source with `pipx`; nothing is published.

## 8. CI / deploy

None — everything runs locally. A future pipeline must call the same `make` targets as section 5.

## 9. Known deviations

- **No pinned Python in mise and no uv:** the venv must see the OS `gi` bindings (`python3-gobject` is not on PyPI-buildable terms without GTK dev headers), so it uses the OS interpreter with `--system-site-packages`, and pip rather than uv.
- **`sudo` in `install-system-deps`:** OS packages cannot come from mise. It is a user-run, pre-Task Makefile target.
- **Unverified:** a clean `mise install` flow; `install` and `run` end-to-end on a machine with the OS packages present; the gitleaks hook. `task` was verified via `go-task-bin` in the venv, and `make test` / `make lint` through the shim.
- **Historical GTK test gap:** the earlier 13 `tests/test_ui.py` failures belonged
  to the retired tray implementation. Sprint 2's current suite passes in
  `fedora-toolbox-45` with the desktop bindings available: 90 tests, including the
  opt-in real Gemini call and real GTK window tests. This does not verify a fresh
  OS-package installation on another machine.
- **bobp distclean capture gap:** `distclean` removes `build/build.out` as intended
  along with the venv; the bobp wrapper then raises `FileNotFoundError` while
  tailing that deleted log. Verify the venv was removed and run `setup` separately.
  Sprint 2 confirmed cleanup, fresh setup, tests, lint and secrets gate afterward.

## 10. Conformance check

Run by Tank at sprint close (`*devops sdlc-check`):

1. `make distclean && make setup && make test && make lint` passes.
2. Every third-party import is declared in `pyproject.toml`; nothing was installed by hand.
3. Every target in section 3 exists in `Taskfile.yml` (or the Makefile for the bootstrap targets) and does what the table says.
4. No doc or script tells people to bypass `make` or install outside `venv/`.
5. `mise.toml` pins `task` and `gitleaks`; `.task/` and `venv/` are gitignored.
6. This sprint's changes followed section 6.
7. `make run` starts and the window appears (needs a desktop session).

---
*Last verified: 2026-12-02 by Tank for the owner-requested make-run/Quit correction. Ordered setup → graceful existing-owner stop → install → launch verified against actual D-Bus owners: new source owner exposes Cleanup, hold mode/portal preserved; Quit releases the owner and exits make run in under1s; installed relaunch exposes Cleanup with mic off and the window left ready. Full real-Gemini suite104passed,17warnings,12.34s,87%coverage; format/lint passed with noC+ functions; git-aware security-scan110commits/8.47MB/no leaks. Prior fresh-venv source validation retained; no fresh OS/bootstrap install claimed. User-requested installed refresh performed; no version bump, commit or push.*

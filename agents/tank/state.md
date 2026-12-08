# Tank State

## Context
- 2026-12-08 Sprint 4 close sdlc-check (uncommitted tree on 4f139b5): CONFORMS.
- Clean-copy rebuild of tracked + untracked non-ignored files in fedora-toolbox-45 (Python 3.15.2) with `PYTHONNOUSERSITE=1` (temp copies removed on exit):
  - `make distclean`: removed caches and `venv/`.
  - `make setup`: installed every declared runtime + dev dep into fresh `venv/`; idempotent on second run.
  - Displayless `make test` (empty `HOME`, no display): 304 passed, 22 skipped, 78% cov (all 21 desktop-display GTK tests + 1 opt-in live-agy test cleanly skipped per SDLC §2).
  - Desktop `make test` while GNOME ScreenSaver was active (`GetActive=true`): 323 passed, 2 failed, 1 skipped (89% cov) in both clean copy and checkout on two frame-clock-dependent GTK widget tests (`test_real_cleanup_action_persists_and_is_independent` [pre-existing] and `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append` [Sprint 4]); verified `gtk-enable-animations=False` and `pump(200)` pass in probes, and Trin verified 325 passed, 1 skipped (90% cov) on unlocked display earlier in Sprint 4. Recorded in SDLC §9.
  - `make lint`: ruff, format (76 files), radon (`CleanupMode.finish` now B(9); only `Dictation.sync` C(14)), vulture, bandit, pylint duplicate-code 10.00/10.
- `bobp make security-scan` in checkout: 247 commits scanned, no leaks found.
- Direct third-party imports (`gi` OS; `msgpack`, `openai`, `typesafe_sdk`, `websockets`; `pytest` in tests) all declared in `pyproject.toml`; no stray dependency files.
- All §3 targets match `Makefile` / `Taskfile.yml`; `mise.toml` pins `task = "3"` and `gitleaks = "8"`; `.gitignore` ignores `venv/`, `.task/`, `.env`; `core.hooksPath` is `.githooks`.
- Routine §6 compliance verified: zero mechanism edits, no version bump, no `make install`/`make run`, no `git commit`/`git push`.
- Step 7 (`make run` / desktop launch) not executed by Tank — release action owned by user.

## Current Task
**Status:** Complete
**Assigned to:** Tank
**Started:** 2026-12-08

### Task Description
Sprint 4 Stage 3 Step 6a `*devops sdlc-check` (Task C.1) and follow-up `B34` truth fix (`*devops sdlc`) resolving Oracle's sole `SDLC TRUE=FAIL` hold from Task C.2 grooming.

### Progress
- [x] Checks 1-7 of `docs/SDLC.md` §10
- [x] Updated `docs/SDLC.md` §9 (`CleanupMode.finish` grade B; locked-screen GTK test flake) and `Last verified` footer
- [x] Checked off Task C.1 in `task.md`
- [x] Posted handoff to `@Oracle *ora groom` in `agents/CHAT.md`
- [x] Resolved `B34` in `docs/SDLC.md` §1 (marked GJS / JavaScript Shell extension column planned / not yet built; no `extension/` dir in repo) and noted fix in `Last verified` footer (`rubric SDLC: TRUE=PASS WHOLE=PASS CLEAN=PASS CLASS=PASS CHECK=PASS GAPS=PASS`)
- [x] Checked off Task C.2 in `task.md` and posted `bobp chat` handoff to `@Smith *user test Sprint 4`

### Blockers
None for SDLC conformance. Note for Smith (`*user test` Task C.3) / Neo: if desktop screen is locked during GTK widget tests, the two frame-clock tests in `tests/test_cleanup_window.py` stall behind GNOME ScreenSaver.

## Next Steps
### Immediate Next Action
Smith runs Task C.3 (`*user test Sprint 4`).

### Waiting On
Owner decisions on release actions (`make run`/`make install`, commit/push) and whether `setup` should set `PYTHONNOUSERSITE=1` (mechanism change).

### Planned Work
- [ ] With SEC-007: lockfile and `security-scan-python` target, documented in SDLC
- [ ] `CLAUDE.md` "Single test" line calls `venv/bin/python3 -m pytest` directly (SDLC 10.4); owner's file

---
*Last updated: 2026-12-08*

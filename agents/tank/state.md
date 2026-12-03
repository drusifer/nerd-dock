# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2026-12-02 Sprint 2 adds optional owner-installed/authenticated agy runtime,
  not a new Python dependency/build mechanism. agy --version reports 1.5.22.
- docs/SDLC.md records availability, independent auth/STT key handling, initial
  source acceptance, CLI transient record/crash caveat and no remote-retention promise.
- Follow-up user bug report authorized actual installed refresh through corrected
  make run. Taskfile sequence changed; Makefile/mise/manifest unchanged.
- Actual source owner147364 replaced installed owner147050, exposed Cleanup and
  preserved hold-mode portal. Quit exited make run0 under1s; both old PIDs absent
  and D-Bus owner absent confirmed. Installed new build was then relaunched with
  Cleanup present/default off, hold true, mic off; window left open for owner.

## Current Task
**Status:** Complete — make-run sequencing and actual installed launch/Quit verified
**Assigned to:** Tank
**Started:** 2026-12-02

### Task Description
Fix owner-reported missing Cleanup after make run: the old single-instance D-Bus
process survives reinstall. Root owns restart helper/tests; Tank owns Taskfile/SDLC.

### Progress
- [x] mise.toml, Taskfile.yml, Makefile shim, .githooks/pre-commit, docs/SDLC.md
- [x] Optional agy 1.5.22 guidance, source-acceptance scope and privacy limits.
- [x] Distclean removed venv; wrapper's documented deleted-log FileNotFoundError
  observed and separately verified. Fresh setup passed.
- [x] Full real-model enabled suite: 94 passed, 3 PyGI deprecation warnings,
  9.52s, 86% coverage. Lint passed with no C-or-worse functions.
- [x] After native-preview correction in same rebuilt environment:90passed,
  3warnings,9.49s,86%; last result-helper extraction13affected pass; latest lint/noC+
  and security108commits/no leaks pass. Earlier94count was withdrawn-design baseline.
- [x] Git-aware security scan passed: 108 commits, 7.94MB, no leaks.
- [x] New application imports are stdlib/existing dependencies; manifest/build
  files unchanged. No installed-app replacement or clean OS bootstrap claimed.
- [x] Follow-up owner request authorizes corrected make run: deps setup only;
  sequential restart helper, install task, then source launch. No process kill.
- [x] SDLC documents five-second existing-owner release deadline and fail-before-
  install behavior; install itself remains unchanged.
- [x] Root restart helper tests5 red→green, cleanup teardown/finally regressions,
  actual GTK Quit3 red→green, active CLI cancellation and mode regressions passed.
- [x] Final full NERD_DOCK_LIVE_AGY=1 suite104passed,17warnings,12.34s,87%;
  format/lint passed with no C+; security110commits/8.47MB/no leaks.
- [x] Actual fixed bobp make run replaced the active owner with current source;
  Cleanup action present/default off, hold portal preserved. Quit released name/
  process and exited run0 under1s; installed fresh build relaunched ready.
- [x] SDLC final mechanism review updated from root's actual receipts. No
  additional tests/builds run by Tank; no version bump/commit/push.

### Blockers
None

### Oracle Consultations
None yet

## Next Steps
### Immediate Next Action
Root returns the user-facing fix summary. The new installed window is already
open, Cleanup is visible and mic is off. Do not restart again or run unchanged
tests; no further mechanism work remains. Commit/push/version remain owner decisions.

### Waiting On
None

### Planned Work
- [ ] No planned work


---
*Last updated: 2026-12-02*

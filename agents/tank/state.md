# Tank State

## Context
- 2026-12-05 Sprint 3 close sdlc-check (uncommitted tree on eb8cfe6): CONFORMS.
- Isolated rebuild of a tree copy with PYTHONNOUSERSITE=1: setup OK, 202 pass/1 skip,
  88% (also with empty HOME), lint OK; security-scan in checkout 224 commits, no leaks.
- Third-party imports all declared; no direct httpx/httpx2 import (openai brings httpx2).
- Without PYTHONNOUSERSITE, setup is satisfied from ~/.local/lib/python3.15/site-packages
  (openai, typesafe-sdk, websockets, msgpack); recorded in SDLC section 9.
- radon never fails the gate (2 grade C functions, both already C at HEAD).
- Owner's app may run from this venv: did not run distclean/run/install in the checkout.
- Owner ran and confirmed the app live this sprint (conductor's report), not Tank.

## Current Task
**Status:** Complete
**Assigned to:** Tank
**Started:** 2026-12-05

### Task Description
*devops sdlc-check for Sprint 3 close.

### Progress
- [x] Checks 1-7 of docs/SDLC.md section 10
- [x] docs/SDLC.md: cleanup providers, lockfile/rules wording, section 9, Last verified

### Blockers
None for the mechanism. Morpheus M3 / Switch SEC-006 doc wording was not yet applied
(USER_GUIDE "Text handling") when checked.

## Next Steps
### Immediate Next Action
Oracle groom: apply M3/SEC-006 before commit. Commit/push remain owner decisions.

### Waiting On
Owner decision on whether setup should set PYTHONNOUSERSITE=1 (mechanism change).

### Planned Work
- [ ] With SEC-007: lockfile and security-scan-python target, documented in SDLC
- [ ] CLAUDE.md "Single test" line calls venv pytest directly (SDLC 10.4); owner's file


---
*Last updated: 2026-12-05*

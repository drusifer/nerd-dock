# Tank State

## Context
- 2026-12-09 `*devops sdlc` (user approved): release steps written into SDLC section 7 and the section 6 release row. Docs only, uncommitted.
- 2026-12-09 Sprint 5 re-close sdlc-check (local `fix`, uncommitted tree on 8570720): CONFORMS.
- Clean copy, `PYTHONNOUSERSITE=1`: distclean, setup, lint pass; real-GTK test (desktop unlocked) 589 passed, 1 skipped, 93% cov; displayless 563 passed, 27 skipped, 83%; security-scan 256 commits, no leaks.
- Not run: `make run`/`install`, fresh OS bootstrap. No commit.

## Current Task
**Status:** Complete (task.md C.1)

## Next Steps
### Immediate Next Action
Oracle runs Task C.2 (`*ora groom`).

### Waiting On
Owner decisions on release actions and whether `setup` should set `PYTHONNOUSERSITE=1`.

### Planned Work
- [ ] With SEC-007: lockfile and `security-scan-python` target, documented in SDLC
- [ ] `CLAUDE.md` "Single test" line calls `venv/bin/python3 -m pytest` directly (SDLC 10.4); owner's file

---
*Last updated: 2026-12-09*

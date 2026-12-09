# Sprint 5 Retrospective: Fix Command

Recorded 2026-12-08 by Mouse from `agents/CHAT.md`, `UAT_PLAN_SPRINT5.md` and `task.md`. Other
personas posted no separate retro entries.

**Result:** `fix` delivers by paste, and `prompt`/`fix` words show in italics. The BackSpace
replacer is built and **off** (`field_replace.ENABLED = False`); the risk is not accepted.
8 build tasks (3 L2, 4 L3, 1 L4) in 3 phases.

**Tests:** 513 passed, 1 skipped, 2 failed on a locked screen; clean copy without a display 490
passed, 26 skipped, 82% coverage. Lint clean. Nothing was tried in a live app.

## Planning

- The owner changed or clarified the target several times during planning. The target moved to the
  text already in the entry box, then the owner turned down a Ctrl+A step: `fix` had to be
  automatic, like `prompt`, in Electron apps, browsers and terminals.
- The team's first designs would have ended paste-only. The redesign (BackSpace plus commit) came
  only after the owner rejected the extra key.
- Planning took many gate round-trips: a story rejection, two rounds of story and architecture
  revision, and a Smith and Switch re-check. About 90 minutes, including the wait for the owner,
  against about 40 for build and close.

## What Went Well

- Shipping the replacer behind an off switch let the sprint finish without a risk decision.
- Gates found real faults before replacement could be enabled: SEC-012, SEC-013, and two Phase 2
  UAT failures that still sent keys.

## What To Improve

- Ask the owner first which box text is the target, which apps matter and whether an extra key is
  acceptable, then design (Cypher, Morpheus).
- Give new view tests the display skip guard; one segfaulted the displayless suite (Neo).
- Records: SEC-012 and SEC-013 have no finding files (Switch); Oracle's groom posted no rubric
  verdicts, so Task C.2 stays open.

## Open Items

1. Owner accepts or declines the risk before replacement is enabled (`task.md` Owner Gate).
2. Live try-out (NDOCK-15). The effect of forwarded keys in real apps is unverified.
3. Two locked-screen GTK tests in `tests/test_cleanup_window.py` unverified; re-run unlocked.
4. Smith's non-blockers: a Compare pick on a remembered-text `fix` drops "check before pasting";
   some Gemini errors say "Cleanup" during `fix`; the guide's First/Jev status line is not shown
   for `fix`.
5. Split the `fix` flow out of `nerd_dock/cleanup_mode.py` (648 lines).

## Phase 4 Addendum: Re-close (2026-12-09)

Recorded by Mouse. The owner reopened the sprint and `fix` became a local find and replace
(`nerd_dock/fix_match.py`), with no model. The phase 1-2 model-based `fix` was removed.

**What we did wrong:** the model-based `fix` built in phases 1-2 was replaced the next day, after
the owner asked whether a model was needed at all. Nobody asked that first; the design started
from the model the app already had. See the 2026-12-09 lesson in `docs/LESSONS.md`.

**Final numbers:** 589 passed, 1 skipped on the unlocked desktop; 563 passed, 27 skipped without
a display. Lint clean. Security scan clean (256 commits). Nothing was tried in a live app.
Replacement is still **off** (`field_replace.ENABLED = False`).

**Open items:**

1. Owner accepts or declines the risk before replacement is enabled (`task.md` Owner Gate).
2. Live try-out (NDOCK-15); nothing about `fix` has been seen in a real app.
3. Smith's two new non-blockers: **Copy old text** appears only after keys are sent (never while
   replacement is off), though the guide calls it the recovery; "Not replaced." may read as a
   failure.
4. Switch (Low): Hangul jamo pass the BackSpace guard; fix before enabling replacement.
5. B55: split the `fix` flow out of `nerd_dock/cleanup_mode.py`.

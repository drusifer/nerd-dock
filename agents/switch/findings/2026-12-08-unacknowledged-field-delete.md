# SEC-011: A sent but unacknowledged delete is reported as "nothing removed" or dropped

- **Severity:** Medium - can remove the owner's text and tell them it is still there; latent while
  replacement is off.
- **Status:** Fixed (verified at Sprint 5 Phase 2 Gate 5a; "refuse after one UNCERTAIN" not required)
- **Verdict:** No blocking findings (blocks NDOCK-17 coding, not the sprint plan or NDOCK-16)
- **Date / author:** 2026-12-08 / Switch
- **Affected:** `docs/sprints/ARCH_SPRINT5.md` sections 4 (flow 5, 9), 5 and 7; ADR-0016 decision 1.
- **Class / reference:** Fail-open error reporting / data integrity; relates to SEC-004.

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Revise the `replace_previous()` contract as below | Before NDOCK-16 fixes the signature |
| Smith | Word the "field may have changed" status and notification | Before NDOCK-17 |
| Trin | Assert each post-delete interruption yields the uncertain outcome | NDOCK-17 UAT |

## Evidence

Section 5 says `False` means "nothing removed, nothing inserted". Section 7 says a delete applied
but never acknowledged ends in `done(False)` with the old text gone. Section 7 also drops the
result on a new dictation or Quit while pending, including after the delete was sent. Design
review only; not reproduced.

## Recommendation

- `done()` takes three outcomes: `REPLACED`, `UNTOUCHED` (no delete sent), `UNCERTAIN` (delete
  sent, not confirmed).
- After the delete is sent, a timeout, key press, focus-out, reset, new dictation or Quit gives
  `UNCERTAIN`: never commit late, never claim "Not replaced", never drop silently. Say the old
  text may be gone; keep both old and corrected text retrievable (not in the notification).
- After one `UNCERTAIN`, refuse replacement for the rest of the process.

## Risk Acceptance

Not accepted.

Severity: Medium | Verdict: No blocking findings | Owner: Morpheus

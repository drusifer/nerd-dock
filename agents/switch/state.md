# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `.agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:** Sprint 2 security design gate has no blocking findings;
  required mitigations are in docs/sprints/USER_STORIES_SPRINT2.md and
  reviews/2026-12-02-sprint2-design.md. This is not implementation approval.
- **Key findings:** Ordinary agy creates a local conversation DB; backend must
  prove isolated state or cleanup of its own artifacts, tool denial and bounded
  subprocess handling. No privacy guarantee is inferred from the grammar prompt.
- **Important notes:** Gitleaks binary/hook/targets and core.hooksPath verified;
  no accepted-risks file or open findings directory. No risk accepted.

## Current Task
- **Status:** Independent warm-ACP/quiet-click source review complete — no blocking findings
- **Assigned to:** Switch
- **Started:** 2026-12-02
- **Description:** Review persistent agy ACP process with fresh session per passage,
  strict permission denial, bounded resources/cancellation and quiet audio events.
- **Progress:** Stable source/tests and ACP v1 primary docs reviewed; actual backend
  same-process/fresh-session/model/namespace/cancel receipts reconciled. Independent
  review has no blocker; root aggregate/installed verification remains separate.
- **Blockers:** None. SEC-004 fixed by removing all document deletion; native
  owned preview is finalized corrected/original once. No risk acceptance.
- **Consultations:** Backend agent reported ordinary CLI conversation persistence.

## Next Steps
- **Immediate next action:** Root completes aggregate gates and current-build
  installation/audibility verification; retain source review in
  reviews/2026-12-02-warm-acp-clicks.md. Do not rerun unchanged tests for this review.
- **Waiting on:** Root final integration and deployment receipt, not a source blocker.
- **Planned work:** Existing make security gate, explicit permission/storage/timeout checks,
  exact-span/focus/private-field refusal and no late insertion after quit.

---
*Last updated: 2026-12-02*

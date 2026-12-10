# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `.agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:**
  - Sprint 5 Gate 2b re-check cleared for the BackSpace redesign (`security gate (design): No blocking findings`), addendum in `reviews/2026-12-08-sprint5-design.md` (C1-C4, H1-H4, H6). Enabling replacement is High, **not accepted**; stays off until the owner accepts the three-sentence statement there (<=90 days).
  - Sprint 4 Phase 3 Gate 5a (`*sec review phase-3`, Task 3.5) cleared (`security gate (phase 3): No blocking findings`). See `reviews/2026-12-08-sprint4-phase3.md`.
  - Sprint 4 Phase 2 Gate 5a (`*sec review phase-2`, Task 2.4) cleared (`security gate (phase 2): No blocking findings`). See `reviews/2026-12-08-sprint4-phase2.md`.
  - Sprint 4 Phase 1 Gate 5a (`*sec review phase-1`, Task 1.4) cleared (`security gate (phase 1): No blocking findings`). See `reviews/2026-12-08-sprint4-phase1.md`.
  - Sprint 4 Stage 1 Gate 2b threat model cleared (`security gate (design): No blocking findings`). See `reviews/2026-12-08-sprint4-design.md`.
- **Key findings:**
  - Sprint 5 Phase 4 Gate 5a (2026-12-09): `security gate (phase 4): No blocking findings`. `fix` is local (fix_match: re/difflib only, no I/O); `ENABLED=False` still first refusal; BackSpace count = code points back to match, newline/emoji/combining/ZWJ refused, SEC-012/013 intact; risk text carries the wrong-near-match clause. Low note: conjoining Hangul jamo (category Lo) pass the guard. Trin note (spoken fix names box words) judged in scope of the risk statement. Secret scan clean (256 commits). No tests run.
  - Sprint 5 Phase 2 Gate 5a (2026-12-08): `security gate (phase 2): No blocking findings`. Off verified: `ENABLED=False` is the first refusal and gates `holds_engine`; only `field_replace.py` forwards keys. C1, C3, C4, H6 pass by inspection; secret scan clean (254 commits). No tests run by Switch; review recorded here and in CHAT only.
  - **Fixed** `SEC-013` (Phase 3 Gate 5a): `replace_box` calls `memory.disturbed()` before the BackSpace loop; regression `test_a_fix_after_an_aborted_removal_forwards_no_key`.
  - Sprint 5 Phase 3 Gate 5a (2026-12-08): `security gate (phase 3): No blocking findings`. Italics are a display tag only (copy stays plain, anchored linear regex); display skip is test-only; secret scan clean (254 commits). No tests run by Switch.
  - **Fixed** `SEC-012`: `Source.at_cursor` plus uncut `target()` and selection check in `still()`.
  - **Fixed** `SEC-011`: three outcomes verified. "Refuse after one UNCERTAIN" NOT required (confirm-or-disable was dropped at the design re-check); SEC-013 covers the real hazard.
  - Before enabling: Switch re-review; owner accepts the ARCH 1 three sentences in `accepted-risks.json` (<=90 days). `ENABLED=False`.
  - Sprint 5 Phase 1 Gate 5a: `security gate (phase 1): No blocking findings` (H1-H4, C3, C4 pass; no delete/key-forward code; `bobp make security-scan` clean, 254 commits).
  - **Fixed** Medium: `SEC-009` (Codex adapter hardening) — verified in Phase 1.
  - **Fixed** Low: `SEC-010` (Prompt-mode defense-in-depth #1–#7 + 50k-char `_PROMPT_RE` test) — Phases 1–2 verified (#1, #2, #3, #5, #6, 50k-char test), Phase 3 verified (#4 sticky `sensitive` + live `private_field` drain/clear & Quit `_results` drain; #7 `docs/USER_GUIDE.md` terminal-newline & `agy` crash-residue disclosures); closed **Fixed** at Phase 3 Gate 5a.
  - Pre-existing Open Low: `SEC-007` (Python deps unlocked/unaudited), `SEC-008` (hold-to-talk open mic).
- **Important notes:** gitleaks 8.30.1, `.githooks/pre-commit`, and `core.hooksPath=.githooks` verified; `bobp make security-scan` clean (247 commits, 0 leaks); Phase 3 bandit clean; `nerd_dock/ibus_engine.py` untouched (`SEC-004` intact); no `accepted-risks.json` (no risk accepted).

## Current Task
- **Status:** Complete
- **Assigned to:** Switch
- **Started:** 2026-12-09
- **Description:** `*sec review`, Settings window shows/edits speech server (`stt.env`) and model names (`models.env`); uncommitted.
- **Progress:** `security gate: No blocking findings`. Key masked, not logged or repeated, file 0600; legacy key never saved or sent elsewhere; model names plain-word only (no option/line injection); `security-scan` clean (288 commits). Low, no action required: own key follows an edited address (intended; optional SERVER_NOTE sentence "The API key is sent to this address.").
- **Blockers:** None.

## Next Steps
- **Immediate next action:** None until replacement is proposed for enabling.
- **Waiting on:** The user (risk decision, before enabling).
- **Planned work:** Re-review before replacement is enabled; `SEC-007` still open.

---
*Last updated: 2026-12-08*

## 2026-12-09 Phase 5 Gate 5a (Task 5.3) - latest, supersedes "not accepted" notes above
- Owner accepted (dialog, reply "sure lets try it", confirmed in session log); recorded in `accepted-risks.json`, expires 2027-03-09 (warn from 2027-02-23).
- `security gate (phase 5): No blocking findings`. Landed tail is an exact suffix; paste-only source has at_cursor False; SEC-012/013 intact; secret scan clean (260 commits). No tests run.
- ENABLED may be set True once Trin 5.2 and Morpheus 5.4 pass (one-line change; the two tests pinning False and guide "This is off" follow).
- Low (docs): USER_GUIDE says terminals always use the last dictation; code uses typed text there, so replacement can run in terminals.

## 2026-12-09 Phase 5 gate (threat re-check)
- Owner Gate 2a: NOT adequate acceptance. Build Phase 5 with ENABLED False is fine; no accepted-risks.json entry. Needs one short plain statement shown to owner, reply recorded verbatim (then 90-day expiry, 2027-03-09 if accepted 2026-12-09). Task 5.3 code review of the diff still pending Neo's 5.1.

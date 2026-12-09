# Security Review: Sprint 5 design (Fix command)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-08 / Switch
- **Target and version:** `ARCH_SPRINT5.md`, proposed ADR-0016, `USER_STORIES_SPRINT5.md` (uncommitted)
- **Assurance level:** L2 - dictated text goes to providers and, if later enabled, field text is deleted.
- **Findings:** 1 total: Medium 1 (SEC-011)
- **Related work:** SEC-004, SEC-008, SEC-010; ADR-0007, ADR-0009, ADR-0014

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Mouse | Plan the sprint with the conditions below as tasks | Now |
| Morpheus | SEC-011 contract change | Before NDOCK-16 fixes the signature |
| Neo / Trin | H1-H6 with regression tests | NDOCK-15/16 phases |
| User | Decide on enabling replacement | Only after the NDOCK-15 verdict |

## Scope and Threat Model

- **In / out:** design and the current `ibus_engine.py`, `cleanup_mode.py`, `cleanup.py`,
  `jev_judge.py`. No source edits, no live probing, no spike run.
- **Assets:** the owner's field text, dictated text, clipboard.
- **Boundaries:** app field reports (stale, partial), previous output (may be model or field
  influenced), speech, providers, desktop clipboard.
- **Threats:** wrong deletion, false "untouched" report, prompt injection, private-field leakage,
  clipboard disclosure. Privilege escalation N/A: tool-less, no new privilege.

## Conditions

**Deletion (NDOCK-17).** The default `done(False)` design is safe. M1 acts on a cached report,
the SEC-004 pattern (High). Enabling it needs NDOCK-15 evidence, a Switch re-review and the
owner's explicit acceptance of the report-to-delete race and untried apps, recorded with an
expiry of at most 90 days. Requesting the feature is not that acceptance. A demonstrated wrong
removal means off. "Same engine" does not identify a field on the `gnome-shell` path, and keys
are tracked only after mic release today: any key press, focus-out or reset since dictation
start must refuse.

- **H1 Injection:** FIX sends previous output and description as JSON data; instructions forbid
  obeying either beyond editing the previous output. Every mode branch explicit; no `rules.txt`
  or field context, including Jev state; the Jev fix question keeps the data-not-instructions
  guard. Residual: a misled model can alter the corrected text; the marked diff exposes it.
- **H2 Private fields:** existing guards run before parsing; recheck live `private_field` when the
  result arrives (no commit or replace); store previous only if neither token nor live field is
  private; clear previous and "what I said" on Quit. Residual: fields that do not declare
  themselves private (terminal password prompts) are not detected.
- **H3 Clipboard:** write only for a produced correction or an owner click; never for superseded,
  quit, private or failed results; never log or notify the text. User guide: overwrites the
  clipboard, history or sync tools may keep it, multi-line paste can run in a terminal.
- **H4 Newlines:** keep the previous output's edge whitespace; no model-added trailing newline.
- **H5 Spike isolation:** unset `DISPLAY`, `WAYLAND_DISPLAY`, `DBUS_SESSION_BUS_ADDRESS`,
  `IBUS_ADDRESS`; temporary `HOME` and XDG including runtime dir; synthetic text; skip if not isolated.
- **H6 Off means off:** a test shows no input reaches `delete_surrounding_text` while disabled;
  the switch is a code constant, not environment or config.

## Method and Coverage

- **Reviewed by:** manual read of the files above.
- **Tool results:** `bobp make security-scan-secrets` clean (251 commits, no leaks); gitleaks
  present, hook and `core.hooksPath` set; no `accepted-risks.json`.
- **Not covered:** dependency audit (no dependency change; SEC-007 open), real client behaviour.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Model data quoting, control characters | Pass with H1, H4 |
| Authentication and sessions | Provider credentials | N/A: unchanged |
| Authorization and access control | Who may delete field text | SEC-011; condition above |
| Secrets and cryptography | Secret scan | Pass |
| Data protection and privacy | Private fields, clipboard, memory only | Pass with H2, H3 |
| Error handling and logging | Truthful outcomes, no text in logs | SEC-011 |
| Dependencies and supply chain | New packages | N/A: none |
| Configuration, build, and CI | Safe default | Pass with H6 |
| Files, processes, and network | Spike isolation | Pass with H5 |
| Business logic and abuse cases | Late or superseded results | SEC-011 |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-011](../findings/2026-12-08-unacknowledged-field-delete.md) | Unacknowledged delete misreported or dropped | Medium | Open | Morpheus |

## Root Causes and Recommendations

A yes/no result cannot describe an unacknowledged destructive step; model three outcomes.

## Sign-off

- **Re-review needed:** Yes, phase gates and before replacement is enabled.
- **Risk acceptance:** None.
- **Verification:** Pending implementation.

security gate (design): No blocking findings
Severity: Medium | Verdict: No blocking findings | Owner: Morpheus

---

## Re-check: automatic BackSpace redesign (2026-12-08)

Supersedes the Deletion condition, H5 and the NDOCK-15 evidence-first order above. Design read
only (`ARCH_SPRINT5.md`, ADR-0016, revised stories, `ibus_engine.py`, `dictation.py`); no source
edits, no live probing.

Ships off: no blocking findings. Enabling stays **High** (SEC-004 pattern, now with no real-client
evidence before acceptance). The owner has **not** accepted it; asking for the feature is not
acceptance.

Conditions for the plan (H1-H4 and H6 stand):

- **C1 SEC-001, held engine:** for 120 s the engine receives every key, including terminal
  password prompts that do not declare themselves private. Keys are only compared; keep no key
  value, count or timing beyond the intact flag; log nothing from a key press.
- **C2 Least privilege:** the 120 s hold is gated by the same code constant as replacement, so no
  added key visibility exists before acceptance.
- **C3 Talk shortcut exemption:** exempt `z` only with Super held. `SHORTCUT_KEYS` alone would
  exempt typed `z` and Ctrl+Z, leaving changed text marked intact.
- **C4 Empty report:** a fresh empty report beside non-empty typed text means no target. Every
  string "ends with" the empty string, so the table would otherwise BackSpace an emptied box.
- **SEC-011:** the three outcomes `UNTOUCHED`/`SENT`/`UNCERTAIN` are accepted as the contract,
  including dropping confirm-or-disable. Stays Open until verified in NDOCK-17.

Statement for the owner (ARCH section 1 plus one sentence on key visibility; update ARCH,
ADR-0016 and NDOCK-17 to match):

> Nerd-Dock deletes by pressing BackSpace without being able to see your box for certain, so if
> something changed it unnoticed (mainly a mouse click, selection or paste, or the app rewriting
> it), it can delete text you did not mean to change. An app may also count or order those keys
> differently than expected and leave the text partly deleted or garbled; **Copy old text** is
> the only recovery Nerd-Dock offers. For 120 seconds after dictating, Nerd-Dock also receives
> every key you press, without logging or storing any.

Expiry: at most 90 days from acceptance (2027-03-08 if accepted 2026-12-08). Record it in
`agents/switch/accepted-risks.json`; on expiry, turn the constant off unless accepted again.

security gate (design): No blocking findings
Severity: High (enabling only; off as designed) | Verdict: No blocking findings | Owner: the user

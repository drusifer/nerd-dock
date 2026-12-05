# Security Review: close-out of Best (Jev), First, names list and key-release changes

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-05 / Switch
- **Target and version:** uncommitted work against `eb8cfe6`, including untracked files
- **Assurance level:** L2 standard — dictated text now reaches an additional third party and the input method reads some key values.
- **Findings:** 4 total: Critical 0, High 0, Medium 0, Low 4, Info 0
- **Related work:** SEC-001 (no key logging); `reviews/2026-12-02-sprint2-implementation.md`

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Switch | SEC-007 scan target | Next sprint |
| Smith | SEC-008 decision | Next sprint |

## Scope and Threat Model

- **In scope / out of scope:** Changed and new source, `pyproject.toml`, docs, tests, `agents/` diffs, the installed typesafe-sdk config, logging and transport code. Out: provider-side retention, live service calls, unchanged adapters.
- **Assets worth protecting:** Dictated text, field context, names list, API keys, microphone.
- **Entry points and trust boundaries:** Microphone and field text (untrusted content), model and Jev responses (untrusted), names file and settings (user-owned), session D-Bus (same user), third-party SDK and APIs.
- **Threats considered:** Information disclosure, prompt injection, tampering with settings, key logging, resource limits. Spoofing and repudiation: no accounts or audit trail in a single-user app.

## Method and Coverage

- **Reviewed by:** Manual read; `via` unavailable.
- **Tool results:** gitleaks 8.30.1. `bobp make security-scan`: 224 commits, no leaks. `gitleaks git --pre-commit . --redact`: no leaks. `gitleaks dir` on a scratch copy of all changed and untracked files: no leaks. `uvx pip-audit` on 19 installed runtime versions: no known vulnerabilities. Offline SDK check with a mock transport (SEC-005). Hook present, executable, `core.hooksPath=.githooks`. No `accepted-risks.json`.
- **Not covered:** Tests and lint not rerun (build line shows 187 passed, 1 skipped); app not run; repository visibility not checked; review and finding files written here are rescanned by the pre-commit hook.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Prompts and model output | Pass: JSON-encoded user turn, data-not-instructions wording, Jev limited to choosing one candidate, response index validated, plain-text widgets |
| Authentication and sessions | Key handling | Pass: env or key file, never logged or shown; local key files are mode 600 |
| Authorization and access control | Caller checks | Pass: `model-on` on session D-Bus is same-user only (see observations) |
| Secrets and cryptography | Secrets in code, logs, history | Pass: scans above; HTTPS default endpoint |
| Data protection and privacy | Minimization and disclosure | SEC-005, SEC-006, SEC-008. Private fields still send nothing |
| Error handling and logging | Text in logs | Pass for new logs (names, timings, booleans only); debug override is SEC-005 |
| Dependencies and supply chain | Pinning and audit | SEC-007 |
| Configuration, build, and CI | Safe defaults | Pass: Cleanup and Compare off by default; no workflow change |
| Files, processes, and network | Paths, limits | Pass: fixed user config paths, names read capped, no retries, 5 s Jev timeout |
| Business logic and abuse cases | Reorder or replay | Pass: stale results dropped by generation and exact-text match |

SEC-001: `ibus_engine.py` compares key values only for releases, against Super and z; nothing is logged or stored and every key still passes through. The updated docstring matches the code and a test covers it.

Committed `agents/` diffs hold a paraphrased owner request and build lines (which include the local home path); no secrets or dictated text. Tests and docs use made-up text.

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-005 | [SDK environment overrides](../findings/2026-12-05-jev-sdk-env-overrides.md) | Low | Closed | Neo |
| SEC-006 | [Data-sharing disclosure](../findings/2026-12-05-data-sharing-disclosure.md) | Low | Closed | Oracle |
| SEC-007 | [Python dependencies unaudited](../findings/2026-12-05-python-deps-unaudited.md) | Low | Open | Switch |
| SEC-008 | [Hold-to-talk open mic](../findings/2026-12-05-hold-to-talk-open-mic.md) | Low | Open | Smith |

## Root Causes and Recommendations

New behavior was documented in its own section while shared statements stayed as before; update the privacy summary with every new recipient.

Observations (no action required):
- `comparison.py:138-144`: `model-on` accepts any name over D-Bus; ignoring unknown names would be tidier.
- `model_switches.py:14-17`: an unreadable settings file turns every model back on.
- `cleanup.py:121-128` (existing): newlines, DEL and C1 characters pass validation; spoken punctuation makes model-written newlines and `/commands` more likely in a terminal field.
- `~/.config/nerd-dock/names.txt` is mode 644; mode 600 suits personal names.
- `.githooks/pre-commit` uses the older `gitleaks protect --staged` form; it works with 8.30.1.

## Sign-off

- **Re-review needed:** No, unless the data sent or its recipients change.
- **Risk acceptance:** None
- **Verification:** Scans above.
- **Pre-push re-check (2026-12-05):** SEC-005 and SEC-006 verified and closed; SEC-007 and SEC-008 stay open (Low). New error messages and logs carry fixed text, setting paths, model names, timings and exception type names, no dictation or keys. `gitleaks dir` on a copy of all changed and untracked files: no leaks; no private dictated text seen in the new docs and agent records. Tests and lint not rerun by Switch.

security gate (design): No blocking findings
security gate (phase close-out): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Neo

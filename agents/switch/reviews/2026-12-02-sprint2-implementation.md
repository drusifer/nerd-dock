# Security Review: Sprint 2 source implementation

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-02 / Switch
- **Target:** Uncommitted cleanup adapter, controller, native-preedit IBus entry,
  stream completion, window/actions and their tests; revised ADR-0007.
- **Assurance:** L2 standard — external agent CLI plus delayed desktop text delivery.
- **Findings:** One High finding, SEC-004, fixed by removing document deletion.

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Review final source against revised architecture and quality evidence | Before source acceptance |
| Trin | Reconcile actual GTK/model/failure receipts in UAT plan | Before source acceptance |
| Oracle | Preserve native-preview and CLI-retention limitations in user docs | Before closeout |

## Scope and threat model

Reviewed assets are dictated text, unrelated document text, credentials and desktop
responsiveness. Entry points are ASR word events, CLI JSON output, saved preference
and IBus focus/reset/key lifecycle. Boundaries are worker/main thread, external
`agy` and Gemini service, and native composition in the target field. Applicable
threats are command/prompt-tool injection, data leakage, unbounded output/jobs,
stale delayed delivery and corruption of unrelated committed text. Remote Google
service internals and universal application compatibility are outside this review.

## Method and coverage

Read the complete new adapter/controller and changed IBus, Dictation, stream,
main/app/window source and relevant tests. Confirmed no `delete_surrounding_text`
or synthetic backspace path remains in application code. The native preedit token
can finalize original/corrected text once and is invalidated on native reset/
focus, new session and shutdown; corrected delivery requires the still-current
owned preview. Key values are not inspected or logged.

Entry checks confirmed installed gitleaks, executable staged git-aware hook,
`core.hooksPath=.githooks`, existing install-hooks/security targets, and no accepted
risk file. Existing `bobp make security-scan` passed: 108 commits, about 7.94 MB,
no leaks. This scanner covers git history; the uncommitted application diff was
reviewed manually and contains no credentials/transcript fixtures from the user.
No dependencies or build mechanisms changed; the project still has its documented
unlocked dependency-audit coverage gap rather than a fabricated audit pass.

Fresh-venv setup passed after cleanup (known bobp deleted-log wrapper defect is
documented). Revised preedit full suite with `NERD_DOCK_LIVE_AGY=1` passed **90
tests**, 3 existing PyGI deprecation warnings, 9.49 seconds, 86% coverage. A final
behavior-preserving controller extraction then passed 13 focused mode tests;
latest lint passed with no C-or-worse complexity. Real CLI probe denied an actual
tool attempt with no sentinel effect. Real isolated GTK probes observed native
live preview, model-corrected commit and original/focus-reset finalization.

Not covered: installed app replacement, real user microphone/shortcut use in all
named desktop applications, OS bootstrap and Gemini remote retention. No claim of
those is part of source acceptance.

## Area checklist

| Area | Result |
|---|---|
| Input handling / injection | Pass: transcript on JSON stdin, no shell, disabled slash expansion, strict denied action namespaces including unsandboxed, tool-step results rejected |
| Authentication / sessions | Pass: cached owner CLI auth, no STT-key reuse or resumed model conversation |
| Authorization | Pass: fresh scoped cleanup profile, no automatic clipboard action, no document deletion |
| Secrets / crypto | Pass: no credentials in changed code/logs; no new cryptography |
| Privacy | Pass with disclosed limits: no Nerd-Dock transcript history, private fields skipped, temporary own CLI records cleaned best effort; failed calls/crashes and remote retention caveat explicit |
| Errors / logging | Pass: fixed sanitized messages, discarded raw stderr, no transcript/model body in notifications |
| Dependencies / supply chain | Pass for change: stdlib/existing deps only; optional owner-installed agy 1.5.22 validated, no new package; unlocked dependency-audit gap retained |
| Build / config / CI | Pass: default off; preference only; existing targets/mechanism unchanged; no release install |
| Files / processes / network | Pass: secure temporary cwd/log/profile, bounded stdin/stdout/result/time, process-group kill, validated own-conversation UUID cleanup only |
| Workflow / stale delivery | Pass: per-session preference/events, final words before model request, single worker/latest pending, invalidation before late commits and explicit recovery |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-004](../findings/2026-12-02-stale-ibus-replacement.md) | Cached cursor proof could delete unrelated document text | High | Fixed: destructive replacement removed | Neo |

## Root cause and recommendations

Mocked surrounding snapshots were stronger than actual GTK lifecycle guarantees.
The correction uses native composition ownership instead of trying to strengthen
stale evidence. Keep real toolkit probes when changing this path. Programmatic
cursor movement may relocate native composition according to toolkit semantics;
this does not authorize deletion or prove universal user-interaction detection.

## Sign-off

- **Re-review:** required when adapter flags/permissions/storage, toolkit composition
  lifecycle or external CLI version changes.
- **Risk acceptance:** None. SEC-004 was fixed, not accepted.
- **Verification:** source review, recorded real CLI/GTK evidence, tests/lint and
  existing git-aware secrets gate as above. Product/UX acceptance is separate.

security gate (phase 2): No blocking findings

security gate (phase 4): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

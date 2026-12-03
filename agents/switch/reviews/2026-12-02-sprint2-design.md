# Security Review: Sprint 2 cleanup design

- **Verdict:** No blocking findings in the design; implementation/runtime verification pending
- **Date / reviewer:** 2026-12-02 / Switch
- **Target and version:** Sprint 2 architecture in `docs/sprints/USER_STORIES_SPRINT2.md`, ADR-0007
- **Assurance level:** L2 standard — external agent CLI and delayed cross-application text mutation
- **Findings:** 0 design defects; runtime obligations below are not claimed verified
- **Related work:** STORY-NDOCK-8..10; agy/input feasibility reports in progress

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | Implement the documented bounds, tool-deny/isolation, target validation and tests | Before implementation acceptance |
| Trin | Verify real CLI output, permission denial, storage cleanup and real IBus behavior | Before UAT pass |
| Switch | Review actual source and runtime evidence; reject any unmet design mitigation | Before phase acceptance |
| Tank | Record the optional agy runtime prerequisite and its limits | Phase 0 |

## Scope and Threat Model

In scope: intended session flow, process contract, model input/output, target
replacement, configuration and recovery surfaces. Out of scope: claims about
Google's remote retention policy or untested application compatibility.

Assets: dictated text, surrounding application text, original-document integrity,
cached credentials and desktop responsiveness. Entry points: ASR words, model
responses, CLI stdout/stderr, saved preference and IBus context/cursor updates.
Trust boundaries: app worker/main thread, external CLI, Gemini service and target
application. Considered threats: prompt/tool injection, credential/context leakage,
local transcript persistence, unbounded output/jobs, stale result replay and
wrong-field deletion. Account provisioning/authentication is delegated to the
owner's existing authenticated CLI; this feature cannot authenticate automatically.

## Method and Coverage

Manual review of the architecture, caller boundaries and existing SDLC. Entry
checks: `command -v gitleaks` found the installed binary; `.githooks/pre-commit`
uses git-aware `gitleaks protect --staged --redact`; `git config core.hooksPath`
is `.githooks`; existing install-hooks and security-scan targets are present.
No `accepted-risks.json` or open findings directory exists. No risk accepted.

Scanners not run at design stage: application code is still being implemented,
and root will run the existing quality gates against the final diff. Runtime
permission/storage tests and actual-app replacement remain pending.

## Area Checklist

| Area | Result |
|---|---|
| Input handling and injection | Pass (design): stdin data, no shell, bounded validated result, slash/skill expansion disabled, CLI tools denied |
| Authentication and sessions | Pass (design): cached CLI auth isolated from STT key; no resumed conversation |
| Authorization and access control | Pass (design): no unrelated tools/context; original session token must remain valid |
| Secrets and cryptography | Pass (design): no credential logging/copy into repo; no new crypto scheme |
| Data protection and privacy | Pass (design): surrounding text local only, private inputs refused, Nerd-Dock history absent; CLI isolation/cleanup must be proved |
| Error handling and logging | Pass (design): sanitized fixed errors; no transcript, model body or stderr logging |
| Dependencies and supply chain | Pass (design): no new Python dependency; optional owner-installed agy recorded by Tank; binary changes require revalidation |
| Configuration, build and CI | Pass (design): cleanup off by default, no release/install or permission escalation |
| Files, processes and network | Pass (design): temporary isolated state, process group deadline, bounded capture; no model prompt in argv |
| Business logic and abuse cases | Pass (design): exact original span validation, permanent invalidation on focus/edit/new session, no late insertion after quit |

## Findings

No findings in the design. Runtime investigation has observed that an ordinary
`agy` invocation creates a conversation database. The architecture explicitly
requires targeted cleanup of only this request's identified records on normal
completion; failed-request/crash residue and service-side
retention must be disclosed. This is a mandatory implementation acceptance check,
not a zero-persistence promise. Never clear the owner's global history. If tool
denial cannot be enforced, reject the integration rather than using prompt-only
safeguards.

## Root Causes and Recommendations

Treat the agent CLI as an external program with tools and persistent state. A
grammar prompt alone provides neither isolation nor a no-history guarantee.
Only pass text through the adapter once its real-binary contract is tested.

## Sign-off

- **Re-review needed:** Yes, after source and runtime evidence are available.
- **Risk acceptance:** None.
- **Verification:** Design review only; implementation and runtime gates pending.

## Revision after actual-client SEC-004

The original cached surrounding-text replacement design is withdrawn. A real
Gtk.Entry can move its cursor without refreshing that evidence, so more cached
checks cannot make document deletion safe. The revised architecture uses native
visible preedit owned by the input method, then one cleaned/original commit;
it removes every document-deletion path. Focus, new session, model error and quit
finalize/invalidate the original preview exactly once. Cleanup-off remains ordinary
immediate dictation.

The revised design has no blocking architectural findings: owning the composition
removes the stale-coordinate destructive operation. SEC-004 itself remains open
until source removal and actual GTK native-preview/focus/error behavior are
verified. Existing CLI permission, bound and retention obligations remain intact.

security gate (design, revised native preview): No blocking findings

security gate (design): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Neo

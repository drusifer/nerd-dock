# Security and architecture review: Warm cleanup and quiet stream cues

- **Verdict:** No blocking findings in the reviewed source and protocol design
- **Reviewer / date:** Switch / 2026-12-02
- **Target:** `cleanup.py`, `acp_transport.py`, `sounds.py`, main/event wiring and
  corresponding cleanup/STT/controller tests in the current working tree.
- **Assurance:** L2 standard — persistent external process, independent sessions,
  cancellation and optional audio subprocesses.
- **Findings:** 0 new blocking findings. Existing SEC-004 remains fixed: this
  change does not restore committed-document deletion.

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | Finish aggregate test/lint/security checks and install/verify the current build | Before delivery |
| Trin | Preserve actual warm-process/session and cue-event evidence with final counts | Before delivery |
| Oracle | Keep warm namespace/session lifetime and measured resource limits accurate | On CLI/lifecycle changes |

## Scope and threat model

Assets are dictated passages, cached authentication, unrelated CLI history,
document integrity and responsive mic/Quit controls. Boundaries are GTK/worker
threads, ACP JSON-RPC, owner-authenticated agy/Gemini and audio playback. Considered
threats are history carryover, request/session confusion, tool/file permissions,
oversized output/records, orphan processes, broad deletion and sound failures
interrupting dictation. Remote service internals and subjective audibility at every
speaker/system setting are outside this source review.

## Method and evidence

This independent review read the final source candidate and tests; it did not run
another test/build or alter application code. Backend scoped receipt is25passed,
1live-probe skip; actual production two-call evidence is in
`agents/neo/agy_warm_spike.md`. Root owns final aggregate checks after integration.
Existing gitleaks binary/staged hook/`.githooks` configuration were rechecked;
no risk acceptance was added. The final root secrets result is not fabricated here.

Actual production calls used one PID159340 with distinct fresh session UUIDs,
`session/close` between passages, and token counts2627/2639. Observed cold/warm
times2.542/1.744seconds are samples, not an SLA or proof of all future server
behavior. The actual namespace was mode0700 and confined to the owned temporary
app directory; cancel returned in0.0004seconds and its group/directory were gone
within3seconds. The measured resident process was about255MiB.

Deterministic ACP tests use an actual small subprocess, not a mocked Python return
value, to verify fresh sessions, unrelated-session chunk exclusion, permission
cancelled responses, filesystem refusal, protocol/result/output bounds, shared
preparation/clean deadline, rotation and cancellation. Actual production probes
cover agy transport/model/session namespace compatibility; the hostile permission
response assertions are deterministic subprocess tests, not represented as a
separate real-provider attack experiment.

## Reviewed invariants

| Area | Result and evidence |
|---|---|
| Independent context | Pass: fresh `session/new`, no load/resume; closing/next-session preparation runs after result delivery; actual fresh UUIDs in reused process |
| RPC identity | Pass: serialized I/O, monotonically increasing integer request IDs, response ID match and per-session text filtering; other session chunks cannot enter the result |
| Permissions | Pass: no FS/terminal client capabilities, permission requests answered cancelled, other client methods unavailable; strict command/unsandboxed/file/web/MCP denies; default customizations excluded |
| Model/output | Pass: selected model/family/effort verified, supported protocol checked, only successful end-turn text accepted; tool/subagent activity rejects output |
| Bounded resources | Pass:32k input,64k result,512k per-RPC received bytes;20s overall clean deadline includes mutex/preparation wait; at most32created sessions before process/namespace retirement |
| Cancellation | Pass: permanent idempotent cancel signals the owned process group immediately; worker disposes/reaps; spawn registration rechecks cancel; idle preparation cannot resurrect a cancelled worker |
| Local records | Pass with disclosed retention: own random mode0700 namespace only; retirement/Quit remove that exact TemporaryDirectory best effort; no broad history/settings/credential deletion; crash residue remains possible |
| Data/logging | Pass: no transcript argv/shell, surrounding document data not sent; fixed sanitized errors and discarded raw stderr; temporary worker records are explicitly disclosed |
| Audio | Pass: low-amplitude broadband transients, no oscillator/per-word cue; bounded one worker/process and three coalesced cues; late spawn reaped, cleanup errors contained, missing/broken playback disables audio only |
| Event timing | Pass: cues follow successful WebSocket enter/final close, not mic toggles; cleanup cue follows actual corrected-text application; callback failures are contained |

Session independence follows ACP's defined conversation boundary; it is not an
OS sandbox or a promise that agy has zero temporary disk state. The worker may
remain resident after Cleanup is switched off; the guide discloses that observed
memory trade-off without adding an irrelevant warning to the window.

## Findings and recommendations

No blocking source issue found. The interim audio-directory-cleanup hardening
suggestion was applied: optional playback cleanup `OSError` no longer propagates
into application start/exit. Revalidate the real ACP contract on agy upgrades;
do not replace fresh sessions with a continued conversation merely for speed.

## Sign-off

- **Risk acceptance:** None.
- **Aggregate verification:** root is running final integration quality gates;
  this report is an independent source/protocol review, not an invented result
  for those unfinished commands or installed-build audibility.
- **Re-review:** if session/capability/permission/model selection, namespace cleanup,
  cancellation or audio process ownership changes materially.

Sources: [ACP v1 session/context boundary](https://agentclientprotocol.com/protocol/v1/session-setup),
[ACP tool and permission responses](https://agentclientprotocol.com/protocol/v1/tool-calls),
[Antigravity ACP interface](https://antigravity.google/docs/cli/acp/).

security gate (warm ACP and quiet cues): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Neo

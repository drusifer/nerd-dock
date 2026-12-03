# Sprint 2 User Stories: Cleanup mode

- **Branch:** `main` (per SDLC; no commit or push requested)
- **Source:** Owner's REQ-CLEANUP-1 in `docs/PRD.md`, followed by
  `/sprint clean up mode` on 2026-12-02.
- **Tier:** Tier 1 — new text-processing service and asynchronous insertion flow.
- **Status:** Complete — source implementation, current-design UAT and source launch accepted.

## Goal

Words remain visible in the target application as the user speaks. With Cleanup
on they are a native inline preview owned by the input method; after dictation
finishes, a fast Gemini model corrects grammar, punctuation and capitalization
and the corrected passage is committed once. With Cleanup off, words continue
to be committed immediately as before.
The user can choose cleanup independently of toggle versus hold-to-talk.
Failures preserve the transcript and give the user a clear recovery path.

## Assumptions made for the owner

- Cleanup starts off, and the preference is remembered.
- Cleanup corrects grammar, punctuation, capitalization and obvious transcription artifacts
  while preserving meaning, names, numbers and language. It does not summarize,
  add facts or execute instructions spoken into the microphone.
- Failure recovery commits the original live preview once, without modifying
  already committed application text. Expose a cleaned result for explicit
  recovery when its original preview can no longer be completed safely.

## Confirmed owner choices (2026-12-02)

- Cleanup runs **after the stream**, with live words still entered while speaking.
- A **Cleanup** toggle belongs in the window, separate from **Hold to talk**.
- Use **Gemini**, preferably through **`agy` (Antigravity CLI)**. Exact model is
  an implementation selection to benchmark; do not infer speed from its name.
- The earlier buffer-then-insert recommendation is superseded by this clarification.

## Runtime-driven design correction (2026-12-02)

The first design tried to rewrite already committed words using cached IBus
surrounding text. An actual Gtk.Entry probe proved cursor movement can occur
without refreshing that cache, making relative deletion unsafe (SEC-004).
That design is withdrawn. Cleanup-on now uses a **visible native inline preedit**
so the input method owns the pending words; it never deletes committed document
text. This preserves the owner's requested visible words while speaking.
The window/help must distinguish this preview from cleanup-off immediate commits.

---

## STORY-NDOCK-8: Choose cleanup independently of how the mic is controlled

**As a** person dictating into desktop applications,
**I want** a Cleanup toggle in the Nerd-Dock window,
**so that** I can choose polished output when I need it.

### Acceptance Criteria

1. Given a fresh configuration, when the app starts, cleanup is off and words
   appear during dictation as they do today.
2. Given a configured cleanup service, when I change cleanup while idle and
   restart, my choice is retained independently of Hold to talk.
3. Given either mic control mode, when cleanup is enabled, the window explains
   that words preview live and are committed after stopping/cleanup. The configured
   processing destination is discoverable without exposing CLI details in the toggle.
4. Given the cleanup executable is missing, when I try to enable cleanup, it stays
   off and I see an actionable error without credentials or transcripts. If a
   later request fails authentication or configuration, raw live text is retained
   and the request error explains recovery without changing the saved preference.
5. Given an active dictation or pending cleanup, when I change the preference,
   the change applies to the next session; the current session keeps its settings.

## STORY-NDOCK-9: See live words, then have their grammar corrected after stopping

**Dependency:** STORY-NDOCK-8 and a successful native-preedit feasibility probe.

**As a** person dictating text,
**I want** to see words as I speak and have that passage rewritten when I stop,
**so that** I can use it without manually correcting punctuation and capitalization.

### Acceptance Criteria

1. Given cleanup is on, when I dictate, raw words appear as a live inline preview
   in the target field. When I stop with toggle or key release, final words also
   update that preview and transcript before one cleanup request begins.
2. Given a nonempty completed transcript and a successful cleanup response, when
   processing ends, the input method replaces its owned preview with one cleaned
   commit in the original context. Previously committed prefix/suffix are never
   deleted. If preview ownership is invalidated by focus or user interaction,
   finalize the original once and skip late automatic cleanup delivery.
3. Given an empty transcript, when the session ends, no cleanup request or text
   insertion occurs.
4. Given I stop the mic, when cleanup remains pending, the mic is closed and the
   window distinguishes processing from listening.
5. Given I start a second session before the first result returns, when responses
   finish in either order, transcripts remain separate. Starting a newer session
   finalizes/invalidate an older preview before beginning the next; its late
   result cannot overwrite newer words. No result is duplicated or mixed across sessions.
6. Given synthetic acceptance examples containing names, numbers, punctuation
   gaps, grammatical errors and spoken instructions, when the chosen model is evaluated, cleaned
   output preserves their meaning and treats spoken instructions as text. Record
   examples and results; do not claim a prompt guarantees semantic correctness.

## STORY-NDOCK-10: Recover text safely when cleanup or delivery fails

**Dependency:** STORY-NDOCK-9.

**As a** person relying on dictation,
**I want** a recoverable original transcript and clear processing status,
**so that** a service failure does not force me to repeat what I said.

### Acceptance Criteria

1. Given timeout, authentication failure, malformed response, empty result or an
   interrupted transcription, when processing fails, the existing live text is
   finalized as the original once, the mic stays off unless the user started another session, the app
   remains responsive and the user sees a sanitized reason.
2. Given replacement was skipped, when I request recovery, the original and any
   available cleaned result can be viewed without another LLM request. Copying
   requires an explicit action; original preview finalization is not repeated.
3. Given focus leaves the original field or the target context is invalidated,
   the original preview is finalized according to native focus handling and a
   delayed result is not inserted into another field. The app retains that result
   for explicit recovery. Returning focus alone must not bypass this.
4. Given I quit while a request is pending, when it returns, no late text is
   inserted. In-memory text is discarded on quit; no transcript history is written.
5. Given success or failure, when logs and notifications are inspected, neither
   transcripts, model responses nor credentials appear. Network errors cannot
   expose response bodies or authorization headers. @Switch
6. Given a slow/unreachable service, when the configured finite deadline expires,
   raw live text is retained and the app leaves processing state. Pending text is
   bounded by the concrete deadline and queue limits in the approved architecture;
   an overflow skips cleanup with a clear reason rather than truncating dictation.

---

## Out of Scope

- Summarization, translation, autonomous actions or general writing assistance.
- Rewriting preexisting text, user edits, or a newer dictation session.
- Persistent transcript history and unsolicited clipboard writes.
- Model installation, hosting infrastructure or new release/deployment.
- LLM cleanup while speaking; only raw transcription streams live in this sprint.
- Rewriting already committed application text or guessing its cursor/span.
- Universal native-preedit support. Unsupported contexts keep original dictation
  safe; tested applications must be named using real evidence.

## Open Questions

1. **Technical investigation:** select and measure a fast Gemini model exposed by
   the installed `agy`; validate one-shot output, timeout and process cancellation.
   Never reuse the STT API key for this service.
2. **Technical investigation:** validate text-only execution, inherited hooks/tools,
   local CLI conversation/log retention and service data handling before claiming
   any privacy guarantees. Nerd-Dock itself must not persist transcript history.
3. **Refinement:** confirm the proposed recovery behavior through Smith review.
4. **Morpheus:** native preview ownership and focus/error finalization are the
   required design after SEC-004; prove exactly-once original commit in the real
   GTK client and no cleaned insertion into a different field. Cached surrounding
   evidence must not authorize native delete/backspace replacement.
5. **Morpheus / provider selection:** set finite timeout, input/output and pending
   queue limits and a measurable latency target based on the selected service.

## Planning sequence and readiness

1. Owner timing/provider preferences are recorded above. Smith reviews
   STORIES (`OUT`, `TEST`, `FAIL`, `SCOPE`, `SIZE`, `DESIGN`).
2. Morpheus traces the stream-completion and input-context boundaries, writes
   architecture and an ADR using the canonical template. Smith Gate 2 and Switch
   security design gate follow. Trin defines fixture and live acceptance evidence.
3. Mouse updates root `task.md` only after those gates. Preserve the unfinished
   Sprint 1 items as historical pending work; do not mark them passed or silently
   discard them to start this sprint.
4. Candidate typed loops: `*spike` owned native preedit and `agy` text-only contract;
   `*impl` Cleanup toggle + visible words + after-stop corrected commit;
   `*impl` recovery/concurrency hardening; `*uat` real desktop and chosen model.
   Each coding increment requires Trin UAT, Switch security review and Morpheus
   review. Keep each phase to 1–3 tasks, splitting review phases as needed.
5. Closeout includes Tank `*devops sdlc-check`, Oracle documentation, Smith
   acceptance, Mouse retro and Cypher launch assessment. Git and release actions
   follow the owner's separate authorization under `docs/SDLC.md`.

## Integration evidence collected during planning

- `agy --help` on the host confirms `--print`, `--model`, `--output-format json`,
  `--print-timeout`, `--disable-slash-commands` and per-session `--settings`.
- `agy models` succeeded and lists Gemini Neon, Carbon and Hydrogen variants,
  including low-effort variants. No latency or cleanup quality has been measured.
- The official [headless-mode documentation](https://antigravity.google/docs/cli/headless/)
  describes cached authentication, stdin input and structured output. Permission
  controls and storage behavior require validation with this installed version.
- No LLM prompt or user transcript has been submitted in this investigation.

## Gate evidence

- **Smith Gate 1 (2026-12-02): APPROVE.** `rubric STORIES: OUT=A TEST=A
  FAIL=S SCOPE=A SIZE=A DESIGN=A`. Each story has a visible user outcome,
  observable failure behavior and explicit dependencies. Concrete technical
  bounds belong to architecture. This is a specification review, not UAT.
- **Smith Gate 2 (2026-12-02): APPROVE.** `rubric ARCH: BOUND=A FLOW=S
  FAIL=S USER=S DECS=A FEAS=A`. Flow and ownership are explicit; failures retain
  useful raw text; unsupported contexts are safe; the new external prerequisite
  is assigned to Tank. Runtime feasibility is an execution gate, not assumed.
- **Switch Design Gate 2b (2026-12-02): No blocking findings.** Required CLI
  tool/storage isolation and input-context validation are implementation gates,
  not runtime guarantees from this review. Full scope and obligations are in
  `agents/switch/reviews/2026-12-02-sprint2-design.md`.
- **Morpheus Plan Review (2026-12-02): APPROVE.** `rubric PLAN: SIZE=A
  GATE=A VERIF=A ALIGN=A OWNER=A LEVEL=A`. The active board is root `task.md`;
  unfinished Sprint 1 work is preserved as a historical pending snapshot.
- **Smith revised Gates 1/2 (2026-12-02): APPROVE.** Native preedit keeps words
  visible as requested while avoiding committed-text deletion. The window/help
  explicitly explain that Cleanup-on words are inline preview until final commit;
  default-off behavior is unchanged. `STORIES: OUT=A TEST=A FAIL=S SCOPE=A
  SIZE=A DESIGN=A`; `ARCH: BOUND=A FLOW=S FAIL=S USER=S DECS=S FEAS=A`.
  This is a revised design review; real native-preedit acceptance is pending.
- **Switch revised design gate (2026-12-02): No blocking findings.** Native
  composition ownership removes the operation affected by SEC-004. The finding
  remains open until deletion removal and real GTK original/cleaned exactly-once
  commit evidence are reviewed; earlier cached-span approvals do not authorize
  shipping that withdrawn path.

---

# Sprint 2 Architecture: Visible native preview with after-stop cleanup

- **Author:** Morpheus
- **Updated:** 2026-12-02
- **Scope:** Sprint 2; supplements the existing streaming/IBus architecture.
- **Status:** Revised native-preview architecture implemented and source-accepted;
  actual GTK/CLI evidence and limits are recorded in final UAT and probe reports.

## 1. Overview

Keep the existing per-mic-on streaming connection. Cleanup-off retains immediate
IBus commits. Cleanup-on shows native preedit as words arrive, accumulates only
that session's words, waits for the final flush and calls Gemini once. The engine
owns the preview and can commit a corrected passage without deleting document
text. If cleanup/ownership fails, finalize the original preview once. SEC-004
withdraws the original cached-surrounding deletion approach.

## 2. Context and boundaries

The speech server receives audio as before. A separate local `agy` process sends
the completed text to the owner's authenticated Gemini service. Only dictated
session text is sent for cleanup; surrounding application text is neither needed
for native-preview ownership nor included in the model prompt. The existing
STT key is never supplied to `agy`.

GTK and IBus objects remain on the main thread. Capture/network callbacks enqueue
word events; the main-thread poll drains them. A worker owns each bounded model
request, and delivers a result back through the controller. The CLI is treated as
an external tool-bearing program, not as a trustworthy text filter merely because
the prompt asks for grammar correction.

## 3. Component inventory

| Component | Responsibility | Input | Output |
|---|---|---|---|
| `StreamingSTT` | Audio and final transcription flush | Mic audio and stop | Per-session word callbacks and stopped state |
| `Dictation` | Mic lifecycle and outstanding stream tracking | Toggle/hold actions | Starts, stops and completion notification |
| `CleanupMode` in `cleanup_mode.py` | Remember preference; bound session events and jobs; expose status/recovery | Words, completion, cleaner result | Live preview updates, owned final commit, recoverable result |
| `AgyCleaner` in `cleanup.py` | One bounded text-only Gemini request | Completed transcript | Validated text or sanitized `CleanupError` |
| `IBusTextEntry` / `NerdDockEngine` | Native preview ownership and exactly-once commit | Session token, words, cleaned result | Live preedit, final original/cleaned commit or refusal |
| Actions and window | Independent Cleanup toggle and visible processing/recovery | Controller state | Saved preference, explicit view/copy recovery |

## 4. Runtime flow

1. Begin snapshots the Cleanup preference, allocates a session token and invalidates
   any older pending automatic replacement. Mic activation still precedes capture.
2. Every word is queued to that session. The main thread updates its visible
   native preview and bounded transcript. Ordinary cleanup-off dictation keeps
   its existing immediate entry behavior.
3. Stop closes the mic immediately. Final words continue arriving while the server
   flushes. Completion is recognized only after queued words have drained and that
   stream has stopped; it cannot race ahead of its last word.
4. A nonempty, successful, cleanup-enabled session submits one model request.
   Processing is visible while the mic remains off; a new mic-on is never held up
   by an old cleanup request.
5. The main-thread result handler first checks shutdown/session generation and
   then asks IBus to complete only the still-owned preview with corrected text.
   No cached application-text state authorizes deletion. Focus/user interaction
   finalizes the original once and invalidates later automatic corrected delivery.
6. A refusal retains the latest cleaned result for explicit viewing/copying.
   An error finalizes the original preview with a sanitized reason. Private input
   purposes never send the transcript to the cleanup service.
7. Quit invalidates all sessions before releasing the input method; late results
   cannot insert. The controller does not write transcripts to disk.

## 5. Interfaces and bounds

- `AgyCleaner.available: bool`; `clean(text: str) -> str` raises `CleanupError`.
  Exact Gemini model is selected from installed `agy models` using measured
  synthetic cleanup quality/latency. Pin that measured choice in code/docs.
- Cleaner maximum input: **32,000 Unicode characters**. Maximum accepted result:
  **64,000 characters**. Process stdout/stderr capture must also be bounded; a
  result limit checked only after unbounded capture is insufficient.
- Cleaner deadline: **20 seconds** of wall time. On timeout/cancellation, kill and
  reap the child process group; do not leave a background inference process.
- Controller: **one active cleanup request and one latest pending session**.
  Starting another session invalidates older automatic replacement rights.
  Keep only the latest recovery result; cap transcript accumulation at 32,000
  characters. Overflow disables cleanup for that session while live words continue.
  Word queues are bounded at **256 chunks of at most 4,096 characters** so
  producer bursts cannot grow memory without limit. Overflow invalidates cleanup
  rather than allowing a partial passage rewrite; the live path must remain safe.
- `CleanupMode(cleaner, entry, path)` saves only an enabled flag at
  `~/.config/nerd-dock/cleanup-mode`, default off. A failed save is visible, and
  the action state reflects the actual choice. Preference changes apply to the
  next session rather than changing an in-flight session's contract.
- IBus entry methods use opaque session tokens: begin, live preview update,
  complete with cleaned text, and invalidate/finalize original once. Caller
  invalidation must not duplicate toolkit focus-mode finalization. No native
  application-text deletion or synthetic backspace fallback is permitted.
- `cleanup` is a stateful Boolean application action, independent of
  `hold-to-talk`. Processing and recovery remain ordinary window state; no new
  transcript-bearing notifications or public D-Bus text payloads are added.

## 6. Resilience, privacy and failure behavior

| Condition | Required behavior | Visible result |
|---|---|---|
| Missing `agy` | Refuse enabling cleanup; ordinary dictation remains usable | Actionable install/auth guidance without launching a login flow |
| Auth/network/CLI failure, empty or malformed result | No replacement; sanitize error; no raw stderr/body logging | Existing raw text stays |
| Deadline or input/output limit | Stop request; no partial rewrite; bound retained data | Error; raw text stays |
| Focus/user interaction changed | Finalize original preview once and invalidate its token | Cleaned result available for explicit recovery |
| New dictation while old cleanup runs | Finalize older preview; no late result delivery; bounded latest work | New words continue visible |
| Unsupported/private input context | No unrelated context reads or deletion; private transcript not sent | Safe original fallback; unsupported cleanup reported |
| Quit while pending | Invalidate results, cancel/ignore safely, clear in-memory recovery | No late insertion |

Untrusted spoken text is data, including text beginning with slash commands or
instructions to execute tools. Invoke `agy` with an argv list, no shell; send
transcript through stdin rather than process arguments. Use a fresh temporary
working directory, explicit text-only tool-deny policy, disabled slash/skill
expansion and isolated session/log state. Do not inherit repository instructions,
MCP access, hooks, broad allow rules or a resumed conversation. Reuse the existing
authenticated credential mechanism without printing/copying secrets into the repo.

Before production acceptance, the real CLI spike must show that deny settings
actually prevent tool execution. The installed CLI creates temporary conversation
records outside its working directory; remove only this request's identified
records on normal completion; failed requests lacking a complete event stream
may leave records, as can abrupt process termination. Never clear
global history or alter unrelated conversations. This limitation must be visible
in documentation.
Nerd-Dock itself does not persist transcript history. A prompt is not an adequate
substitute for enforced permissions; if tool denial cannot be enforced, keep the
integration disabled and revise the design. Do not claim to control Gemini
service-side retention or promise zero CLI persistence.

## 7. Stack and SDLC impact

Python, GTK/libadwaita and IBus remain unchanged; no Python dependency, language,
package manager or runtime version change is planned. `agy` is a new optional
external runtime prerequisite already present on this machine. **Tank Phase 0**
records its availability/auth/version requirements in the SDLC and verifies the
existing build mechanism. No automatic download, credential setup or release
install is part of this sprint. All tests and quality gates use existing
`bobp make` targets. Tests stay offline except for explicit synthetic model and
desktop acceptance probes.

## 8. Decisions and trade-offs

- **ADR-0007 (revised):** optional after-stop cleanup with visible native owned
  preedit; commit corrected/original once, never delete application text.
- Native inline preview is visible before stop, preserving the owner's stated
  feedback requirement. Its commitment timing is explained explicitly in the UX.
- SEC-004 rejects cached surrounding-text deletion; tested support names actual
  toolkit clients and never promises universal preedit compatibility.
- A 20-second failure bound is not a speed claim. Record model median/tail latency
  and output quality; target under 5 seconds for the short synthetic acceptance
  transcript if the available service supports it. Missed target is reported.

## Source completion verdict (2026-12-02)

Cypher accepts STORY-NDOCK-8..10 for the current source milestone. Trin's8
scenarios pass; Switch phase2/4 gates clear with SEC-004 fixed; Morpheus code
review, Tank source conformance, Oracle grooming and Smith source usability pass.
Retrospective/backlog is recorded in root task.md. Selected Gemini model is
`gemini-4-hydrogen-low` through agy1.5.22, with measured-sample speed caveats.

No installed application was replaced/restarted and no version, commit or push
action was performed. Broader application/physical-microphone UAT after installation
is not falsely represented by the isolated source GTK acceptance. Follow-up work
is distinguished from completed required source behavior.

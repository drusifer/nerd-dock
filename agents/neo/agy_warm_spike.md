# Finding: Warm Antigravity process with fresh cleanup sessions

- **Type:** Runtime integration spike and benchmark
- **Date / author:** 2026-12-02 / Neo backend subagent
- **Status:** Production transport and scoped regressions pass; root owns final gates
- **Related work:** Owner's request to keep Antigravity running between cleanups

## Question and Context

The original adapter started `agy` for every passage, waited for generation, then
started a second CLI process to delete that passage's record before returning.
Can a persistent process remove this overhead without sharing transcript history?
The investigation used synthetic text, cached authentication and the existing
`gemini-4-hydrogen-low` model. No model switch or credential copying was required.

## Method and Evidence

The installed `agy acp --help` exposes a JSON-RPC stdio server and custom app-data
namespace. Official ACP defines each `session/new` as its own context/history.
Actual `agy` 1.5.22 supports `session/new`, `session/set_config_option`,
`session/prompt`, and `session/close`. `session/delete` returns method-not-found,
so the implementation does not rely on it.

An initial server probe measured initialize at about 0.11 s, first session creation
at 0.72–0.90 s, and later fresh session creation at 0.02–0.03 s. Setting the full
model ID explicitly returns `model=gemini-4-hydrogen`, `thought_level=low`.
Each passage uses a new session; no `load`, `resume` or prior conversation ID is sent.

### Actual production AgyCleaner probe

Both calls below exercised the final production class, not a mock server.

| Call | Full clean() time | PID | Fresh prompt session |
|---|---:|---:|---|
| First, cold server | 2.542 s | 159340 | `8cebe298-9534-4b03-9811-24fde9d2a5da` |
| Second, warm server | 1.744 s | 159340 | `860d9806-e85e-4e2c-9a9e-7914267493b5` |

The first corrected `she dont has 42 invoices for Alice` and the second corrected
`there is three meeting tomorrow with Alice at 9 am`. Names, numbers and meaning
were preserved. Input token counts were 2627 and 2639; the second passage did not
include the first transcript's conversation history. Recorded RPC order was:

`session/new → model selection → prompt → session/close → session/new → model selection → prompt → session/close`

The historical one-shot short probe was 4.01 s. These are short, variable service
samples, not a controlled broad latency ranking or guaranteed response time.
Warm-up on enable/startup can move server initialization before the user stops talking.

### Lifetime, memory, permissions and records

- The observed warm process had RSS **260,920 kB**, about **255 MiB**. Retaining
  this process trades idle memory for avoiding repeated startup.
- The private namespace was `~/.gemini/nerd-dock-cleanup-v9qnc9r4`, mode **0700**.
  `--app-data-dir` requires a relative app namespace, not an absolute path.
  It reuses cached authentication while keeping this worker's records out of the
  user's normal `antigravity-cli` namespace.
- The server starts in its private directory, loads the local cleanup agent,
  disables default customizations and retains strict file/command/web/MCP denies.
  The ACP client advertises no filesystem or terminal capabilities, denies every
  permission request, and rejects all other server-to-client requests. Tool-call
  updates make cleanup fail safely rather than inserting an action report.
- Results return before background `session/close` and next-empty-session
  preparation. There is no separate record-deletion CLI on the delivery path.
- Each session is closed after use. The worker is retired after at most 32 created
  sessions and its private namespace is removed, bounding closed-session cache
  and local-record accumulation. The next worker is prepared in the background.
- Cancellation returned in **0.0004 s** in the production probe. The process group
  disappeared and the exact private namespace was removed within the three-second
  observation window. No unrelated process or user history was removed.
- Ordinary teardown removes the private namespace after killing/reaping the
  server. Abrupt process/machine failure can still leave that directory behind.
  Google account/service retention remains outside Nerd-Dock's control.

## Implementation and Verification

`cleanup.py` retains `AgyCleaner.available`, synchronous worker-only `clean(text)`,
sanitized `CleanupError`, and nonblocking permanent `cancel()`. New `prepare()`
returns immediately and uses one serialized background warm-up; it creates an
empty, model-selected session without requesting model inference.

`acp_transport.py` owns bounded JSON-RPC framing and refusal of client capabilities.
Each clean call has one overall 20-second deadline, including time waiting for
ongoing warm-up. Existing 32k input-character, 64k result-character and 512k
per-RPC captured-byte bounds remain. Exceptions reset the worker; a subsequent
request starts a fresh one. No fallback to a different provider/model is performed.

Test-first: process-reuse/fresh-session regression failed against the old adapter
before implementation. Scoped receipt: **25 passed, 1 skipped, 96 deselected in
2.72 s** with `bobp make test ARGS='-q -k "test_cleanup.py or test_acp_cleanup.py"'`
inside the Fedora 45 toolbox. The skip is the explicit live-model test; the separate
production two-call probe above covers the actual server.

Coverage includes separate session IDs in one process, worker rotation, unrelated
session chunks, permission and filesystem denial, malformed responses, input/output
bounds, timeouts, cancellation of inference children, cancellation before launch,
idle-worker teardown, private-namespace cleanup and the shared warm-up/clean deadline.
Root owns final formatting, full suite, lint, security review and installed-app check.

## Alternatives and Conclusion

- A persistent `stream-json` conversation would retain previous transcript context;
  rejected because the requested speed improvement must preserve independent passages.
- Keeping per-passage processes and merely moving record deletion after delivery
  would reduce some latency but retain repeated startup; ACP removes both costs.
- Selecting a new model was unnecessary; keep the already measured Hydrogen-low.

Proceed with the persistent ACP worker and a fresh session per passage. The app
conductor should call `prepare()` when Cleanup is enabled, or on startup when its
remembered preference is on, and continue to call `cancel()` on Quit.

## Sources

- [Antigravity ACP and cached authentication](https://antigravity.google/docs/cli/acp/)
- [ACP session setup and independent context](https://agentclientprotocol.com/protocol/v1/session-setup)
- [ACP initialization](https://agentclientprotocol.com/protocol/v1/initialization)
- [ACP prompt turns and session updates](https://agentclientprotocol.com/protocol/v1/prompt-turn)

Temporary probe code stayed under `/tmp`, outside production modules. Production
probe namespaces and process groups were confirmed removed; no user history was
cleared, package installed, credentials copied, version changed, commit or push made.

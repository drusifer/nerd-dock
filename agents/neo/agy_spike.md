# Finding: Gemini cleanup through agy

- **Type:** Tool evaluation / benchmark
- **Date / author:** 2026-12-02 / Neo backend subagent
- **Status:** Complete for CLI adapter; desktop acceptance belongs to the sprint UAT
- **Related work:** REQ-CLEANUP-1, STORY-NDOCK-9, ADR-0007

## Question and Context

Can the installed authenticated `agy` CLI correct a completed dictation quickly,
with bounded execution, no shell interpolation and no silent fallback model?
Scope is synthetic text and CLI behavior; no microphone/user transcript was sent.
The investigation was bounded to three available low-effort Gemini variants.

## Method and Evidence

`agy --version` reports **1.5.22**. `agy models` lists the selected model IDs.
The same short synthetic input asked for grammar repair while preserving Alice,
three meetings and 9 AM. Each invocation used a fresh temporary cwd and log file,
stdin `stream-json`, and per-session strict permissions with command/file/web/MCP
denies. stdout was parsed as NDJSON; only SUCCESS result text is accepted.

| Model | Wall time | CLI-reported model duration | Result |
|---|---:|---:|---|
| `gemini-4-hydrogen-low` | 4.01 s | 2.19 s | Correct grammar, names and numbers |
| `gemini-4-carbon-low` | 5.35 s | 3.51 s | Correct grammar, names and numbers |
| `gemini-4-neon-low` | 5.55 s | 3.82 s | Correct grammar, names and numbers |

These are one short sample per model, not a broad latency ranking or service SLA.
Hydrogen-low is the fastest measured sample and is `DEFAULT_MODEL`; no Flash alias
was invented. A later custom cleanup profile reduced input context from roughly
10k to 2.5k tokens; its separate synthetic correction took 4.06 s wall.

The final production `AgyCleaner` also corrected `she dont has 42 invoices for
Alice` to `She doesn't have 42 invoices for Alice.` in the opt-in integration test.

### Permission and storage probes

- A direct hostile synthetic request explicitly asked the default CLI agent to
  invoke `run_command` and touch a temporary sentinel. CLI emitted a tool ERROR:
  permission denied by the configured rule. The sentinel did not exist afterward.
  The adapter additionally rejects any result containing a tool step, even if
  the overall CLI result status is SUCCESS.
- A custom `cleanup` main-agent profile restricts instructions, plugins, skills
  and command policy. **The init event still advertises tools** even for an empty
  tools list: the profile is not evidence of OS-level tool isolation. Enforcement
  relies on strict CLI permission rules; this is not a standalone security sandbox.
- Temporary cwd/log and `ANTIGRAVITY_APP_DATA_DIR`/`ANTIGRAVITY_GEMINI_DIR` did not
  isolate CLI conversation storage. The CLI created a UUID-named database under
  `~/.gemini/antigravity-cli/conversations/`.
- The synthetic stdin prompt was absent from `history.jsonl` in the observed run.
  This does not prove that every CLI version has identical storage behavior.
- `agy conversations clean --yes <exact-created-UUID>` removed our own record.
  The adapter validates the UUID from its own init event and performs only that
  best-effort cleanup, bounded to three seconds. It never trims global history,
  changes user settings, removes other conversations or sets `historySize=0`.
- Failed/abruptly terminated calls can leave CLI records; agy/account service
  retention and trusted global customization behavior remain outside Nerd-Dock's
  no-transcript-logging guarantee. Nerd-Dock writes no transcript history.

## Alternatives

| Approach | Benefit | Limitation | Outcome |
|---|---|---|---|
| New `agy` request per passage | Reuses authenticated CLI; no conversation context reuse | Roughly 4 s measured startup + generation; transient CLI record | Selected |
| Persistent stream-json session | Official docs describe avoiding startup overhead | Accumulates conversation context and couples passages | Deferred |
| Plain shell `agy -p "$text"` | Short command | Transcript in argv; shell interpolation risk if built incorrectly | Rejected |
| Direct Gemini API | Could offer simpler transport | Requires separate credentials/provider setup beyond requested CLI preference | Not pursued |

## Conclusion and Follow-up

Proceed with `AgyCleaner.available` and `clean(text) -> str`, raising sanitized
`CleanupError`. Bounds: 32,000 input characters, 64,000 result characters,
512,000 CLI-output bytes, 20-second request deadline and up to three additional
seconds for exact-own-record cleanup. Timeout terminates the process group.
Newer dictation/quit invalidation is handled by the root-owned session coordinator.

Test-first red confirmed missing cleanup module before implementation. Final
targeted receipt: **16 passed, 70 deselected in 5.95 s**, including a real model
call, using:

`toolbox run --container fedora-toolbox-45 env NERD_DOCK_LIVE_AGY=1 bobp make test ARGS='-q -k test_cleanup.py'`

Default test runs skip only the explicitly opt-in real-model probe. Synthetic CLI
tests cover argument injection, output caps, failures, malformed replies, tool
attempts, exact UUID cleanup and group termination including a child process.
Root owns the final combined format/lint/security/full-suite verification.

Temporary probe conversations were deleted by their own exact UUID. No production
package, model, credentials or global CLI configuration was installed or changed.

### Sources

- [Official headless input/output contract](https://antigravity.google/docs/cli/headless/)
- [Official CLI permission rules](https://antigravity.google/docs/permissions?tab=cli)
- [Official CLI settings](https://antigravity.google/docs/cli/reference)
- [Official custom-agent configuration](https://antigravity.google/docs/subagents)

## Next Action

- **Root / Neo:** combine adapter with session/input/UI implementation and run
  whole-project quality gates; document CLI retention caveat in the user guide.
- **Trin / Smith:** verify live words followed by after-stop replacement using a
  real input context and the selected model; keep app compatibility evidence exact.

# SEC-009: Codex adapter leaves active tool features, inherited user config, and unbounded turn reads open

- **Severity:** Medium — Codex is the default cleanup/prompt model (`DEFAULT = "Codex"`); in prompt mode spoken text is evaluated as instructions, and leaving `view_image`, other default-on CLI features, inherited `~/.codex` config, and unbounded turn reads open weakens the tool-less and bounds guarantees of `STORY-NDOCK-14`, though single-user voice-only input, `readOnly` sandbox, disabled shell/exec/web/MCP, and `TEXT_ITEMS` rejection bound exploitability.
- **Status:** Fixed (verified 2026-12-08 at Sprint 4 Phase 1 Gate 5a; see `reviews/2026-12-08-sprint4-phase1.md`)
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-08 / Switch
- **Affected:** `nerd_dock/codex_server.py:33-91`, `nerd_dock/codex_server.py:155-236` (verified against installed `codex-cli 0.174.0`)
- **Class / reference:** CWE-250 (Execution with Unnecessary Privileges), CWE-400 (Uncontrolled Resource Consumption), `STORY-NDOCK-14` AC1/AC4

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Switch | Re-check `codex features list` and offline `config/read` whenever `codex-cli` is upgraded past `0.174.0` | On future `codex-cli` upgrade |

## Evidence

- **Reproduce / detect:**
  1. `codex features list | grep "true$"` on installed `codex-cli 0.174.0` shows these tool/capability features enabled by default (`stable`, `true`) and absent from `nerd_dock/codex_server.py:31-42` (`DISABLED`):
     `view_image`, `sleep_tool`, `remote_plugin`, `browser_use_external`, `in_app_browser`, `in_app_local_automation`, `skill_mcp_dependency_install`, `tool_call_mcp_elicitation`.
  2. Offline `codex app-server` probe (isolated empty `CODEX_HOME` containing synthetic `config.toml` with `developer_instructions = "SECRET_DEV_INSTR"`, zero network calls) launched with `nerd_dock.codex_server.server_arguments()` and queried via `config/read` returned:
     - `"developer_instructions": "SECRET_DEV_INSTR"`
     - `"project_doc_max_bytes": 32768` (enabling `~/.codex/AGENTS.md` loading)
     - `"history": {"persistence": "save-all", "max_bytes": null}`
     - `"include_environment_context": true`, `"include_apps_instructions": true`, `"include_permissions_instructions": true`, `"include_collaboration_mode_instructions": true`
     - `"features": { ..., "remote_plugin": true, ... }` (plus default-on `view_image` and `sleep_tool`).
  3. Manual source review of `nerd_dock/codex_server.py:151-188` and `nerd_dock/acp_transport.py:66-76`:
     - `thread/start` sets `sandbox="read-only"`, `approvalPolicy="never"`, and `baseInstructions`, but does not set `developerInstructions=""` or `approvalsReviewer="user"`.
     - `CodexCleaner._ask()` calls `self._connection.read(deadline)` in an unbounded `while True:` loop; `AcpConnection.read()` only checks `len(self._buffer) > self.maximum_bytes` per single line, not cumulative bytes across a turn (unlike `AcpConnection.call()`).
     - `CodexCleaner._ask()` does not verify `params.get("threadId") == thread["thread"]["id"]` on incoming notifications.
     - `CodexCleaner._ask()` does not raise on server-initiated JSON-RPC requests (`"id" in message`), even though `AcpConnection.read()` denies them (`_deny`); compare `AgyCleaner._Reply.receive()` (`cleanup.py:139-140`).
- **Observed:** `ARCH_SPRINT4.md` §6 states that `codex` disables all tools via `--disable` and relies on `codex_server.py` unchanged beyond passing `mode`; on installed `codex-cli 0.174.0`, `view_image` and other default-on features remain enabled, user `config.toml`/`AGENTS.md` instructions are inherited, and `_ask()` lacks cumulative turn byte limits, `threadId` checks, and server-request rejection.
- **Confidence:** High — directly observed in `codex_server.py` source and reproduced offline against `codex-cli 0.174.0` `config/read` and `generate-json-schema`.

## Impact and Reachability

- **Scope:** Runtime, default adapter (`Codex`).
- **Reachability:** Reachable whenever the owner issues a `prompt` command with Codex selected (or enabled in `First`/`Best`/`Compare`). Input comes only from the owner's local microphone and `names.txt` (field context is excluded in prompt mode; there is no remote untrusted caller).
- **Impact:**
  1. Under `sandbox="read-only"` and `approvalPolicy="never"`, an enabled read-only tool such as `view_image` can read a local image file on disk before `CodexCleaner._ask()` observes `item/started` (`imageView`) and kills the server process group — violating `STORY-NDOCK-14` AC1 ("rejects any tool ... rather than executing it").
  2. Inherited `~/.codex/config.toml` `developer_instructions`, `~/.codex/AGENTS.md`, and `include_environment_context=true` can leak unrelated host/user instructions into prompt mode or alter prompt-mode behavior across passages.
  3. A runaway delta stream in `_ask()` is bounded only by the 30 s timeout, not `MAX_BYTES`, and an unexpected server-initiated JSON-RPC request without an accompanying non-text item would not mark the turn as an attempted action.

## Recommendation

- **Fix:** Proposed patch for Neo in `nerd_dock/codex_server.py` (all flags verified offline against `codex-cli 0.174.0`):
  1. Expand `DISABLED` to include: `"view_image"`, `"sleep_tool"`, `"remote_plugin"`, `"browser_use_external"`, `"in_app_browser"`, `"in_app_local_automation"`, `"skill_mcp_dependency_install"`, `"tool_call_mcp_elicitation"`.
  2. In `server_arguments()`, add explicit config overrides:
     ```python
     "-c", 'developer_instructions=""',
     "-c", "project_doc_max_bytes=0",
     "-c", 'history.persistence="none"',
     "-c", "include_environment_context=false",
     "-c", "include_apps_instructions=false",
     "-c", "include_permissions_instructions=false",
     "-c", "include_collaboration_mode_instructions=false",
     ```
  3. In `thread/start` params, pass `"developerInstructions": ""` and `"approvalsReviewer": "user"`.
  4. In `CodexCleaner._ask()`:
     - Reject any server-initiated request (`if "id" in message: raise CleanupError("Codex attempted an action.")`).
     - Filter notifications by `thread_id = thread["thread"]["id"]` (ignore notifications with a mismatched `params.get("threadId")`).
     - Enforce cumulative received byte bound (`MAX_BYTES`) across the turn's `read()` loop (e.g., track bytes or add a `read_bytes` / cumulative counter on `AcpConnection` or estimate serialized/raw length per turn).
  5. Pre-validate `prompt_body = request_text(text, context, mode)` before acquiring `_io_lock` / starting the server, and acquire `self._io_lock` with `timeout=max(0.0, deadline - time.monotonic())` (matching `AgyCleaner`).
- **Verify:**
  - Offline `codex app-server` `config/read` confirms `developer_instructions=""`, `project_doc_max_bytes=0`, `history.persistence="none"`, `include_environment_context=False`, and `view_image`/`sleep_tool`/`remote_plugin` disabled.
  - Unit tests in `tests/test_codex_server.py` confirm `server_arguments()` flags, `thread/start` `developerInstructions`/`approvalsReviewer`, rejection of `"id" in message`, `threadId` mismatch filtering, and cumulative `MAX_BYTES` turn cap.
- **Alternatives rejected:** Dropping `CodexCleaner` or switching to `codex exec` per passage — unnecessary; the targeted CLI flags and `_ask()` checks close the gaps cleanly while preserving warm latency. Note that Codex's CLI lacks an allowlist-empty `--tools ""` flag (unlike Claude/Gemini), so `codex features list` must be re-checked on future Codex CLI upgrades.

## Risk Acceptance

Not accepted.

Severity: Medium | Verdict: No blocking findings | Owner: Neo

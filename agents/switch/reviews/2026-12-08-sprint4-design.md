# Security Review: Sprint 4 Prompt Command Design (`REQ-PROMPT-1`, Gate 2b)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-08 / Switch
- **Target and version:** Sprint 4 architecture (`docs/sprints/ARCH_SPRINT4.md`), `docs/sprints/USER_STORIES_SPRINT4.md` (`STORY-NDOCK-11`..`14`), `docs/DECISIONS.md` (`ADR-0014`, `ADR-0015`), and current adapter/controller baseline in `nerd_dock/`
- **Assurance level:** L2 standard — `REQ-PROMPT-1` intentionally shifts spoken user input from quoted transcription data to evaluated LLM instructions across all four adapters (Codex, Claude, Gemini/`agy`, Inkling) and Jev
- **Findings:** 2 new (Critical 0, High 0, Medium 1, Low 1, Info 0); 2 pre-existing open Low (`SEC-007`, `SEC-008`)
- **Related work:** `ADR-0007`, `ADR-0008`, `ADR-0009`, `ADR-0011`, `ADR-0013`, `SEC-004` (closed), `SEC-005` (closed), `SEC-006` (closed), `SEC-007` (open Low), `SEC-008` (open Low), `reviews/2026-12-05-closeout-best-first-names.md`

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Mouse | Plan Sprint 4 phases (`*sm plan sprint`), scheduling `SEC-009` (Codex adapter hardening) and `SEC-010` (prompt defense-in-depth items) as explicit implementation deliverables | Immediate next step |
| Neo | Implement `ARCH_SPRINT4.md` plus `SEC-009` and `SEC-010` hardening items, and add an alarm-guarded 50k-char `_PROMPT_RE` ReDoS test | Before Sprint 4 Phase Gate 5a |
| Trin | Verify tool/permission/action rejection across all 4 adapters, cross-mode warm isolation (`agy` reset + `codex` per-thread `baseInstructions`), private-field short-circuit, and SEC-004 preedit replacement | Before Sprint 4 UAT pass |
| Switch | Review implemented phase diffs, verify `SEC-009` and `SEC-010` fixes, and re-run `bobp make security-scan` | Sprint 4 Phase Gate 5a |

## Scope and Threat Model

- **In scope / out of scope:**
  - *In scope:* Sprint 4 design (`ARCH_SPRINT4.md`, `USER_STORIES_SPRINT4.md`, `ADR-0014`, `ADR-0015`) and verification of its security assumptions against the current implementation of `nerd_dock/cleanup.py`, `nerd_dock/acp_transport.py`, `nerd_dock/codex_server.py`, `nerd_dock/other_models.py`, `nerd_dock/tinker_cleanup.py`, `nerd_dock/jev_judge.py`, `nerd_dock/cleanup_mode.py`, `nerd_dock/names.py`, `nerd_dock/model_race.py`, `nerd_dock/best_cleanup.py`, `nerd_dock/first_cleanup.py`, `nerd_dock/comparison.py`, `nerd_dock/model_choice.py`, `nerd_dock/ibus_engine.py`, `nerd_dock/window.py`, `nerd_dock/transcript_view.py`, `nerd_dock/app.py`, and installed CLI/SDK behavior (`codex-cli 0.174.0`, `claude 2.1.336`, `agy 1.5.24`, `openai`).
  - *Out of scope:* Provider-side remote retention policies, live paid LLM API probes, and explicitly deferred Sprint 3 backlog items (`model_choice.py` silent Codex fallback B1, Bluetooth mic B45, `SEC-007` lockfile, `SEC-008` open-mic decision).
- **Assets worth protecting:**
  - Local workstation integrity and confidentiality (filesystem, shell, network, local credentials/API keys, `~/.codex`/`~/.gemini` config and history).
  - Spoken prompts, model responses, surrounding focused-field text, password/private-field inputs, and `names.txt`.
  - Committed document integrity in focused applications (`SEC-004`) and desktop responsiveness.
- **Entry points and trust boundaries:**
  - *Untrusted/semi-trusted inputs:* Microphone ASR stream (owner's speech or ambient audio, intentionally evaluated as instructions in prompt mode), LLM responses (Codex, Claude, Gemini, Inkling), Jev choices, focused-field surrounding text (untrusted third-party content in browsers/editors/terminals — excluded in prompt mode), user-owned `names.txt`.
  - *Trust boundaries:* GTK/IBus main thread ↔ worker threads; Nerd-Dock ↔ local agent CLIs (`codex app-server`, `agy acp`, `claude`) over stdio JSON-RPC/pipes; Nerd-Dock ↔ remote HTTPS APIs (Tinker/Inkling, TypeSafe/Jev); Nerd-Dock ↔ focused desktop applications via IBus preedit/commit.
- **Threats considered (STRIDE):**
  - *Elevation of privilege / tool execution:* Spoken prompt (or adversarial speech/mishearing) instructs a local agent CLI to execute shell commands, read/write local files, browse URLs, invoke MCP servers, spawn subagents, or request permissions. Mitigated by CLI/protocol/API tool denial; Codex gap tracked in `SEC-009`, Claude hardening in `SEC-010`.
  - *Tampering / indirect prompt injection:* Untrusted text already in the focused field hijacking prompt evaluation (`ARCH_SPRINT4.md` eliminates this via 3-layer `context=""` exclusion in `CleanupMode`, `request_text`, and `JevJudge`), cross-mode instruction bleed on warm servers (`AgyCleaner` full process/namespace reset on profile change; `CodexCleaner` per-thread `baseInstructions` + `SEC-009` `developer_instructions`/`AGENTS.md` suppression), committed document corruption (`SEC-004` preserved: zero deletion paths, `replace_passage` matches raw `session.text`), and terminal escape/control injection (`SEC-010` DEL/C1 check + `USER_GUIDE.md` multi-line newline disclosure).
  - *Information disclosure:* Private/password field leakage (short-circuits before `parse_command()`; `SEC-010` tightens `drain()` + clears `transcript`), log/notification body leakage (metadata-only logs and static sanitized errors; `SEC-010` clamps `OPENAI_LOG` mirroring `SEC-005`), in-memory retention after Quit (`SEC-010` clears `BestCleaner`/`FirstCleaner` `_latest` and drains `_results`), and `agy` temporary namespace crash residue (disclosed).
  - *Denial of service:* Regex backtracking in `_PROMPT_RE` (verified strictly linear O(N), <0.7 ms on 50k-char inputs), oversized inputs/outputs/streams (`32k` input, `64k` output, `512 KB` ACP cap, timeouts; `SEC-009` closes Codex turn-loop byte cap, `SEC-010` adds Claude stdout cap), and GTK-thread diff stalls (prompt mode renders plain `((SAME, answer),)` with zero `SequenceMatcher` diff cost).
  - *Spoofing & Repudiation:* N/A — single-user local workstation application with no multi-user accounts, authentication server, or audit-log requirement; external provider auth uses the owner's existing CLI sign-in or mode-0600 API key files.

## Method and Coverage

- **Reviewed by:** Manual architecture and source-code review against all adapter, orchestrator, IBus, and UI files; offline CLI/SDK inspection (no live paid LLM requests).
- **Tool results:**
  - Mandatory entry checks: `gitleaks version` → `8.30.1`; `.githooks/pre-commit` exists, executable (`0755`), runs `gitleaks protect --staged --redact`; `git config core.hooksPath` → `.githooks`; `agents/switch/accepted-risks.json` absent (no accepted risks; no expiring acceptances).
  - `bobp make security-scan` (`gitleaks detect --source .`): **PASS** — 247 commits scanned (15.39 MB in 1.25 s), 0 leaks found.
  - Offline CLI/SDK checks: `codex features list` (`codex-cli 0.174.0`), `codex app-server generate-json-schema`, offline `codex app-server` `config/read` & `thread/start` probe in isolated temp `CODEX_HOME`, `claude --help` (`2.1.336`), `agy --help` / `agy acp --help` (`1.5.24`), `openai._utils._logs` source inspection, and Python benchmark of `_PROMPT_RE` on 50k–100k char adversarial strings (<0.7 ms).
- **Not covered:**
  - Sprint 4 implementation code does not exist yet (design gate); `pytest`, `ruff`, `bandit`, and Phase Gate 5a diff review are pending implementation.
  - Live remote model behavior probes (real Codex/Claude/Gemini/Inkling/Jev calls) are deferred to UAT/verification; `pip-audit` lockfile scan remains open under pre-existing `SEC-007`.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | `_PROMPT_RE` ReDoS safety, 3-layer field-context exclusion, `names.txt` JSON framing + fail-loud validation, Jev bounded index choice, plain-text GTK widgets, control-char output validation | `SEC-010` (Pass on `_PROMPT_RE` linear time, context exclusion, Jev index check, GTK `use_markup=False`; Low hardening for DEL/C1 chars & fail-closed `mode` check) |
| Authentication and sessions | Per-passage ephemeral/isolated sessions, warm `agy` reset on mode switch, warm `codex` per-thread `baseInstructions`, existing owner CLI/key auth unchanged | `SEC-009` (Pass on `agy`/`claude`/`inkling`/`jev` session isolation; Medium Codex gap for inherited `developer_instructions`/`AGENTS.md`/`history.persistence`) |
| Authorization and access control | Tool-less isolation across all 4 adapters (CLI flags, ACP/JSON-RPC permission denial, empty API tools), recipient selection unchanged (ADR-0009), no new D-Bus actions | `SEC-009`, `SEC-010` (Pass on `agy`, `inkling`, `jev`, ADR-0009 recipients; Medium Codex enabled features `view_image`/`sleep_tool`/`remote_plugin` + missing request rejection; Low Claude `--permission-prompts none`) |
| Secrets and cryptography | No secrets in code/logs/history, hardcoded HTTPS `BASE_URL` for Inkling & Jev, no secrets in `PROMPT_INSTRUCTIONS`, `gitleaks` clean | Pass (`bobp make security-scan` 0 leaks; static `PROMPT_INSTRUCTIONS`; fixed HTTPS endpoints) |
| Data protection and privacy | Private/password field gate before `parse_command()`, zero field context egress in prompt mode, Quit memory clearing, `USER_GUIDE.md` disclosures | `SEC-010` (Pass on private-field ordering before `parse_command()` and context exclusion; Low hardening for `drain()` sticky `sensitive`, Quit clearing of `_latest`/`_results`, and `USER_GUIDE.md` terminal/crash-residue notes) |
| Error handling and logging | Metadata-only logging (`mode`, counts, ms, error type), static sanitized errors in UI/notifications, SDK debug-log clamps | `SEC-010` (Pass on `CleanupMode`, `JevJudge` SEC-005 clamp, static sanitized errors; Low `OPENAI_LOG` clamp for `InklingCleaner`) |
| Dependencies and supply chain | No new Python deps, OS packages, external CLIs, or build targets in Sprint 4 (`ARCH_SPRINT4.md` §7) | `SEC-007` (pre-existing Open Low: Python deps unlocked/unaudited; no new supply-chain surface added by Sprint 4) |
| Configuration, build, and CI | Cleanup and Compare remain default-off; no new settings files or CI/workflow changes; Routine SDLC class | Pass (no build/CI/workflow changes; safe defaults preserved) |
| Files, processes, and network | Process-group `SIGKILL` on timeout/cancel, mode-0700 isolated temp dirs, stdin/JSON-RPC transport (no prompt in argv/shell), streaming byte/char caps | `SEC-009`, `SEC-010` (Pass on `agy`, `inkling`, `jev`, process-group kill, no prompt in argv; Medium Codex cumulative turn byte cap; Low Claude stdout cap & `names.txt` pre-check before spawn) |
| Business logic and abuse cases | SEC-004 no committed-text deletion (`replace_passage` matches raw `session.text`), `(text, mode)` group cache key, session identity checks on queued/late results, bare `prompt` skip without LLM call, Jev failure never substitutes unjudged answer | Pass (all invariants hold in design; verify in Phase Gate 5a) |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-009 | [Codex adapter leaves active tool features, inherited user config, and unbounded turn reads open](../findings/2026-12-08-codex-tool-and-transport-hardening.md) | Medium | Open | Neo |
| SEC-010 | [Prompt-mode defense-in-depth gaps across output sanitization, SDK logging, private-field drain, and Quit memory clearing](../findings/2026-12-08-prompt-mode-defense-in-depth.md) | Low | Open | Neo |
| SEC-007 | [Python dependencies are unlocked and not part of security-scan](../findings/2026-12-05-python-deps-unaudited.md) *(pre-existing)* | Low | Open | Switch |
| SEC-008 | [Hold to talk can leave the mic open when Super is released first](../findings/2026-12-05-hold-to-talk-open-mic.md) *(pre-existing)* | Low | Open | Smith |

## Root Causes and Recommendations

- **Blocklist drift in external agent CLIs (`SEC-009`):** Unlike `ClaudeCleaner` (`--tools ""`) and `AgyCleaner` (`tools: [finish]`), `CodexCleaner` relies on a `--disable` feature blocklist and inherits `~/.codex/config.toml` defaults unless explicitly overridden. As `codex-cli` evolves (`0.174.0` added/enabled `view_image`, `sleep_tool`, `remote_plugin`, etc.), blocklists drift silently. Hardening `codex_server.py` per `SEC-009` closes all observed gaps on `0.174.0`, and future Codex CLI upgrades should re-check `codex features list` and `config/read`.
- **Consistent boundary checks across adapters (`SEC-010`):** Applying uniform pre-spawn `names.txt` validation, SDK logger clamps (`OPENAI_LOG` alongside `TYPESAFE_LOG_LEVEL`), DEL/C1 control-char filtering, fail-closed `mode` checks, and complete Quit memory clearing eliminates small discrepancies across the four adapters and two group orchestrators.
- **Architectural soundness:** The core Sprint 4 architecture (`ADR-0014` explicit `mode` dispatch; `ADR-0015` 3-layer field-context exclusion, `rules.txt` exclusion, warm `agy` process reset on profile change, private-field gate before `parse_command()`, linear-time `_PROMPT_RE`, `SEC-004` preedit preservation, and plain scrollable response rendering) is sound and has **no High or Critical blocking design defects**.

## Sign-off

- **Re-review needed:** Yes — Sprint 4 Phase Gate 5a (verify `SEC-009`, `SEC-010`, and full implementation diff against `STORY-NDOCK-14`).
- **Risk acceptance:** None
- **Verification:** Design review + offline CLI/SDK checks + `bobp make security-scan` clean; implementation tests and Phase Gate 5a pending.

security gate (design): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: Neo

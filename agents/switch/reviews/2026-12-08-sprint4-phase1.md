# Security Review: Sprint 4 Phase 1 — Prompt Parser & Hardened Single-Model Adapters (Gate 5a)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-08 / Switch
- **Target and version:** Uncommitted Sprint 4 Phase 1 diff over `4f139b5` (`main`) — `nerd_dock/prompt_command.py`, `nerd_dock/cleanup.py`, `nerd_dock/codex_server.py`, `nerd_dock/other_models.py`, `nerd_dock/tinker_cleanup.py`, `nerd_dock/model_choice.py`, and Phase 1 unit tests (`tests/test_prompt_command.py`, `tests/test_codex_server.py`, `tests/test_acp_cleanup.py`, `tests/test_other_models.py`, `tests/test_tinker_cleanup.py`, `tests/test_model_choice.py`, `tests/test_comparison.py`)
- **Assurance level:** L2 standard — implements the primary prompt-mode trust-boundary parser and tool-less isolation across all four external LLM adapters (Codex, Gemini/`agy`, Claude, Inkling)
- **Findings:** 0 new (Critical 0, High 0, Medium 0, Low 0, Info 0); 1 closed (`SEC-009` Medium -> Fixed); 1 partially remediated & open for Phases 2–3 (`SEC-010` Low); 2 pre-existing open Low (`SEC-007`, `SEC-008`)
- **Related work:** `reviews/2026-12-08-sprint4-design.md` (Gate 2b), `SEC-009` (Fixed), `SEC-010` (Open — Phase 1 items verified), `docs/sprints/ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, `docs/sprints/UAT_PLAN_SPRINT4.md` (Phase 1 PASS)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Perform Phase 1 code review (`*lead review phase-1`, Task 1.5) against `ARCH_SPRINT4.md`, `ADR-0014`, and `ADR-0015` | Immediate next step |
| Neo | Complete remaining `SEC-010` items in Phase 2 (#1 `JevJudge.pick()` mode validation, #5 `BestCleaner`/`FirstCleaner` `cancel()` `_latest` clear) and Phase 3 (#4 private-field drain/clear & Quit `_results` drain, #7 `docs/USER_GUIDE.md` disclosures) | Phases 2–3 implementation |
| Switch | Verify remaining `SEC-010` items and Phase 2–3 diffs at Phase Gates 5a (Tasks 2.4 and 3.5) | Phases 2–3 Gate 5a |

## Scope and Threat Model

- **In scope / out of scope:**
  - *In scope:* Full Phase 1 source diff (`nerd_dock/prompt_command.py`, `nerd_dock/cleanup.py`, `nerd_dock/codex_server.py`, `nerd_dock/other_models.py`, `nerd_dock/tinker_cleanup.py`, `nerd_dock/model_choice.py`), supporting transport (`nerd_dock/acp_transport.py`), Phase 1 unit tests, `SEC-009` remediation, Phase 1 items of `SEC-010` (#1, #2, #3, #6, 50k-char `_PROMPT_RE`), and installed `codex-cli 0.174.0` / `openai` SDK runtime verification.
  - *Out of scope:* Phase 2 multi-model orchestrators (`model_race.py`, `first_cleanup.py`, `best_cleanup.py`, `jev_judge.py`, `comparison.py`), Phase 3 `cleanup_mode.py`/GTK UI/`USER_GUIDE.md`, live paid LLM network requests, and pre-existing `SEC-007`/`SEC-008`.
- **Assets worth protecting:**
  - Local workstation integrity (shell, filesystem, network, `~/.codex`/`~/.gemini` config & history, local API keys).
  - Spoken prompts, model responses, focused-field surrounding text (must never egress in prompt mode), and `names.txt`.
  - Application responsiveness and memory bounds.
- **Entry points and trust boundaries:**
  - *Untrusted/semi-trusted inputs:* Spoken transcript parsed by `parse_command()`, LLM responses from all 4 adapters, focused-field `context` (excluded in prompt mode), `names.txt` (user-owned, validated fail-loud).
  - *Trust boundaries:* Nerd-Dock ↔ local agent CLIs (`codex app-server`, `agy acp`, `claude`) over stdin/stdout pipes/JSON-RPC; Nerd-Dock ↔ remote Tinker HTTPS API (`InklingCleaner`).
- **Threats considered (STRIDE):**
  - *Elevation of privilege / tool execution:* Checked all 4 adapters for tool denial, config suppression, permission rejection, and process-group `SIGKILL` on violation.
  - *Tampering / prompt injection & cross-mode bleed:* Checked 3-layer `context` exclusion (`request_text`), `rules.txt` exclusion (`instructions(PROMPT)`), `names.txt` JSON framing, `AgyCleaner` full process/temp-dir reset on profile change, `CodexCleaner` per-thread `baseInstructions` + empty `developerInstructions`/`developer_instructions`/`project_doc_max_bytes=0`, and DEL/C1 control-char rejection in `validated_text()`.
  - *Information disclosure:* Checked metadata-only logging (no prompt/context/response logging), sanitized error messages (`FAILED` / static `CleanupError`), `openai` logger clamp (`OPENAI_LOG=debug` mitigated), and `history.persistence="none"` on Codex.
  - *Denial of service:* Checked `_PROMPT_RE` linear-time structure + 50k-char alarm test, `MAX_INPUT_CHARS`/`MAX_OUTPUT_CHARS`/`MAX_CLI_BYTES`/`MAX_BYTES` bounds, Codex cumulative turn byte cap, Claude bounded non-blocking pipe reader with process-group `SIGKILL`, and deadline-bounded `_io_lock`.
  - *Spoofing & Repudiation:* N/A — single-user local desktop utility with no multi-user auth server or audit-log requirement; external provider credentials remain unchanged.

## Method and Coverage

- **Reviewed by:** Manual line-by-line review of full Phase 1 diff and new modules (`nerd_dock/*.py`, `tests/*.py`), offline `codex app-server` `config/read` probe against `codex-cli 0.174.0`, `openai._utils._logs` source inspection, mandatory gitleaks entry checks, and `bobp make security-scan`.
- **Tool results:**
  - Mandatory entry checks: `gitleaks version` → `8.30.1`; `.githooks/pre-commit` executable (`0755`, `gitleaks protect --staged --redact`); `Taskfile.yml` defines `install-hooks` and `security-scan-secrets`; `git config core.hooksPath` → `.githooks`; `agents/switch/accepted-risks.json` absent (no accepted or expiring risks).
  - `bobp make security-scan` (`gitleaks detect --source .`): **PASS** — 247 commits scanned (15.39 MB in 923 ms), 0 leaks found.
  - Independent offline `codex-cli 0.174.0` `config/read` probe (isolated temp `CODEX_HOME` with synthetic `config.toml` `developer_instructions = "SECRET_DEV_INSTR"`, `[mcp_servers.synthetic_srv]`, and `AGENTS.md`): **PASS** — returned `developer_instructions == ''`, `project_doc_max_bytes == 0`, `history.persistence == 'none'`, `web_search == 'disabled'`, all 4 `include_*` flags `False`, `mcp_servers.synthetic_srv.enabled == False`, and all 18 `DISABLED` features `False`.
  - `openai._utils._logs.setup_logging()` inspection: confirmed `OPENAI_LOG` only sets the `"openai"` logger level (does not touch `httpx`), so `logging.getLogger("openai").setLevel(logging.WARNING)` in `tinker_cleanup.py:50` fully closes `SEC-010` #2.
  - Prior Phase 1 gates verified: `bobp make test` (284 passed, 1 skipped, 89% cov) and `bobp make lint` (ruff, radon ≤ B on Phase 1 modules, vulture, bandit clean, pylint 10.00/10) reported in `docs/sprints/UAT_PLAN_SPRINT4.md`.
- **Not covered:**
  - Phases 2–3 code is not yet implemented (`SEC-010` items #1 `JevJudge`, #4, #5, #7 remain open for those phase gates).
  - Live paid remote LLM API calls were not executed (out of scope per UAT/security rules).
  - Python dependency vulnerability scanning (`pip-audit` lockfile) remains tracked under pre-existing open Low `SEC-007`.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | `_PROMPT_RE` linear-time & ReDoS test; fail-closed `validate_mode()`; `context`/`rules.txt` exclusion in prompt mode; `names.txt` JSON framing + fail-loud; DEL/C1 control-char rejection in `validated_text()` | Pass (`prompt_command.py:32-39,57-71`, `cleanup.py:53-57,118-164`, `tests/test_prompt_command.py:68-154`; `SEC-010` #1 Phase 1 verified) |
| Authentication and sessions | Per-passage ephemeral Codex threads with `developerInstructions=""`, `project_doc_max_bytes=0`, `history.persistence="none"`; `AgyCleaner` full process/temp-dir reset on profile change + `_profile = ""` in `_reset()`; per-passage Claude & stateless Inkling | Pass (`codex_server.py:54-63,181-194`, `cleanup.py:302-319,375-396`; `SEC-009` Fixed, `SEC-010` #6 verified) |
| Authorization and access control | All 4 adapters tool-less; Codex 18 `DISABLED` features + `"id" in message` & `TEXT_ITEMS` rejection + `approvalsReviewer="user"`; Claude `--permission-prompts none`, `--tools ""`, `--safe-mode`, `--strict-mcp-config`; Agy `tools: [finish]` & `_Reply` rejection; Inkling no `tools` | Pass (`codex_server.py:33-65,209-236`, `other_models.py:143-160`, `cleanup.py:60-105,167-211`, `tinker_cleanup.py:61-69`; `SEC-009` Fixed, `SEC-010` #3 verified) |
| Secrets and cryptography | No hardcoded secrets or credentials in diff/new files; hardcoded HTTPS `BASE_URL` in `tinker_cleanup.py`; `gitleaks` clean | Pass (`bobp make security-scan` 0 leaks; manual diff read) |
| Data protection and privacy | Zero field-context egress in prompt mode across all 4 adapters; zero prompt/response logging; `OPENAI_LOG` debug clamp; `history.persistence="none"` on Codex | Pass for Phase 1 (`SEC-010` #2 verified; #4, #5, #7 tracked in `SEC-010` for Phases 2–3) |
| Error handling and logging | Sanitized static error messages (`FAILED`, mode-labeled `CleanupError`); `UnicodeDecodeError` in `ClaudeCleaner` sanitized without echoing raw bytes; no transcript/prompt content in exceptions or logs | Pass (`codex_server.py:170-175`, `other_models.py:183-205`, `tinker_cleanup.py:72-76`, `cleanup.py:156-164`) |
| Dependencies and supply chain | No new dependencies, manifests, or external CLIs added in Phase 1 | `SEC-007` (pre-existing Open Low; no new supply-chain surface added) |
| Configuration, build, and CI | No changes to `Makefile`, `Taskfile.yml`, CI workflows, or `.githooks/pre-commit`; safe defaults unchanged | Pass (no build/CI/hook modifications) |
| Files, processes, and network | `start_new_session=True` + `os.killpg(..., SIGKILL)` on timeout/overflow/cancel; mode-0700 empty temp dirs; stdin/JSON-RPC transport (no prompt in argv); Codex cumulative `MAX_BYTES` + `threadId` filter + deadline-bounded `_io_lock`; Claude `_communicate_bounded` `MAX_CLI_BYTES` cap; pre-spawn validation across all 4 adapters | Pass (`codex_server.py:155-236`, `other_models.py:47-212`, `cleanup.py:416-466`; `SEC-009` Fixed, `SEC-010` #3/#6 verified) |
| Business logic and abuse cases | `ModelChoice` forwards `mode=PROMPT` and rejects unknown modes; same-mode warm `agy` reuse vs cross-mode full reset; invalid `names.txt` fails fast before touching warm processes or spawning `claude`/`openai` | Pass (`model_choice.py:51-56`, `tests/test_model_choice.py:33-45`, `tests/test_acp_cleanup.py:99-183`, `tests/test_other_models.py:68-81`, `tests/test_tinker_cleanup.py:85-98`) |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-009 | [Codex adapter leaves active tool features, inherited user config, and unbounded turn reads open](../findings/2026-12-08-codex-tool-and-transport-hardening.md) | Medium | Fixed | Switch |
| SEC-010 | [Prompt-mode defense-in-depth gaps across output sanitization, SDK logging, private-field drain, and Quit memory clearing](../findings/2026-12-08-prompt-mode-defense-in-depth.md) *(Phase 1 items #1 partial, #2, #3, #6 & 50k-char test verified; Phases 2–3 items #1 `JevJudge`, #4, #5, #7 remain open)* | Low | Open | Neo |
| SEC-007 | [Python dependencies are unlocked and not part of security-scan](../findings/2026-12-05-python-deps-unaudited.md) *(pre-existing)* | Low | Open | Switch |
| SEC-008 | [Hold to talk can leave the mic open when Super is released first](../findings/2026-12-05-hold-to-talk-open-mic.md) *(pre-existing)* | Low | Open | Smith |

## Root Causes and Recommendations

- None new. Phase 1 cleanly resolved `SEC-009` and all scheduled Phase 1 items of `SEC-010` with zero security regressions.
- Operational reminder carried from `SEC-009`: whenever `codex-cli` is upgraded past `0.174.0`, re-run `codex features list | grep "true$"` and the offline `config/read` probe to catch any newly added default-on tool features.

## Sign-off

- **Re-review needed:** Yes — Sprint 4 Phase 2 Gate 5a (Task 2.4) and Phase 3 Gate 5a (Task 3.5) to verify remaining `SEC-010` items and Phase 2–3 diffs.
- **Risk acceptance:** None
- **Verification:** Full Phase 1 diff reviewed; `bobp make security-scan` PASS (247 commits, 0 leaks); independent offline `codex-cli 0.174.0` `config/read` probe PASS; `openai._utils._logs` verified; Phase 1 `bobp make test` (284 passed, 1 skipped) and `bobp make lint` (bandit clean) green.

security gate (phase 1): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Morpheus

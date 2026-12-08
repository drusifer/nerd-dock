# UAT Plan: Sprint 4 — Prompt Command (`REQ-PROMPT-1`)

- **Stories / criteria:** `STORY-NDOCK-11`, `STORY-NDOCK-12`, `STORY-NDOCK-13`, `STORY-NDOCK-14` (`docs/sprints/USER_STORIES_SPRINT4.md`); `ARCH_SPRINT4.md` (`ADR-0014`, `ADR-0015`); `SEC-009` (`agents/switch/findings/2026-12-08-codex-tool-and-transport-hardening.md`); `SEC-010` (`agents/switch/findings/2026-12-08-prompt-mode-defense-in-depth.md`)
- **Environment and build:** Uncommitted Sprint 4 Phases 1–3 tree over `4f139b5` (`main`); Linux, Python venv (`--system-site-packages`), GTK 4 / libadwaita desktop display, installed external CLIs `codex-cli 0.174.0`, `claude 2.1.336`, `agy 1.5.24`.
- **Date / tester:** 2026-12-08 / Trin (QA Guardian & Lead SDET)
- **Entry conditions:** Phases 1–2 closed (Tasks 1.1–2.5); Phase 3 implementation complete (Tasks 3.1–3.3). All scripted tests and isolated probes use temp directories, mocked/scripted models/judges, real-GTK widget tests, or offline CLI config/flag queries only. No live desktop run, no real LLM/Jev network calls, and no mutation of `~/.config/nerd-dock/` or `~/.codex/`.
- **Exit conditions:** Every Sprint 4 acceptance criterion (`STORY-NDOCK-11`..`14`, Smith Gate 2 Notes #1–#3, `SEC-009`, `SEC-010` #1–#7) has passing reproducible evidence across Phases 1–3; `bobp make test` and `bobp make lint` pass with zero regressions and radon ≤ B across all Sprint 4 modules.

## Quality Gates (Phase 1)

- `bobp make test`: **PASS** — `284 passed, 1 skipped, 24 warnings in 9.95s`, total coverage **89%** (`nerd_dock/prompt_command.py` 100%, `nerd_dock/cleanup.py` 95%, `nerd_dock/model_choice.py` 93%, `nerd_dock/tinker_cleanup.py` 91%, `nerd_dock/other_models.py` 83%, `nerd_dock/codex_server.py` 74%). The 1 skip is the pre-existing real-model probe in `tests/test_cleanup.py`.
- `bobp make lint`: **PASS** — `ruff check`, `ruff format --check` (76 files formatted), `radon cc -s -nb` (all Phase 1 modules grade ≤ B; pre-existing `CleanupMode.finish` C-13 is scheduled for Phase 3 refactor), `vulture` clean, `bandit` clean, `pylint duplicate-code` 10.00/10.
- Trace-annotate note: session executed outside Claude Code; `bobp trace-annotate` does not cover this runtime.

## Quality Gates (Phase 2)

- `bobp make test`: **PASS** — `300 passed, 1 skipped, 24 warnings in 9.49s` (+16 new Phase 2 tests, zero regressions), total coverage **89%** (`nerd_dock/best_cleanup.py` 100%, `nerd_dock/first_cleanup.py` 100%, `nerd_dock/jev_judge.py` 100%, `nerd_dock/model_race.py` 99%, `nerd_dock/comparison.py` 94%, `nerd_dock/model_choice.py` 92%, `nerd_dock/compare_pane.py` 100%, `nerd_dock/diff_view.py` 100%). The 1 skip is the pre-existing real-model probe in `tests/test_cleanup.py`.
- `bobp make lint`: **PASS** — `ruff check`, `ruff format --check` (76 files formatted), `radon cc -s -nb` (all Phase 2 modules grade ≤ B: `Comparison.start` B-9, `BestCleaner._judged` B-8, `Comparison._fill_group_boxes` B-6, `JevJudge.pick` B-6, `BestCleaner.clean` B-6, `BestCleaner._collect` B-6; `first_cleanup.py`, `model_race.py`, `model_choice.py` all grade A), `vulture` clean, `bandit` clean, `pylint duplicate-code` 10.00/10.
- Trace-annotate note: session executed outside Claude Code; `bobp trace-annotate` does not cover this runtime.

## Quality Gates (Phase 3 / Full Sprint 4)

- `bobp make test`: **PASS** — `325 passed, 1 skipped, 29 warnings in 10.16s` (+25 new Phase 3 tests, +102 total tests vs Sprint 3 baseline, zero regressions), total coverage **90%** (`nerd_dock/cleanup_mode.py` 94%, `nerd_dock/transcript_view.py` 97%, `nerd_dock/window.py` 98%, `nerd_dock/app.py` 79%, `nerd_dock/prompt_command.py` 100%, `nerd_dock/best_cleanup.py` 100%, `nerd_dock/first_cleanup.py` 100%, `nerd_dock/jev_judge.py` 100%, `nerd_dock/model_race.py` 99%, `nerd_dock/cleanup.py` 95%, `nerd_dock/comparison.py` 94%, `nerd_dock/model_choice.py` 92%, `nerd_dock/compare_pane.py` 100%, `nerd_dock/diff_view.py` 100%). The 1 skip is the pre-existing real-model probe in `tests/test_cleanup.py`.
- `bobp make lint`: **PASS** — `ruff check`, `ruff format --check` (76 files formatted), `radon cc -s -nb` (all Sprint 4 modules grade ≤ B; `CleanupMode.finish` refactored from C-13 down to **B-9**; `CleanupMode._accept` B-9, `CleanupMode.drain` B-7, `CleanupMode.sync` B-7, `CleanupMode._keep_aside` B-6, `TranscriptView.show_text` B-6, `NerdDockWindow.show_cleanup` B-7, `NerdDockApp._refresh` B-8; only pre-existing untouched `Dictation.sync` remains C-14), `vulture` clean, `bandit` clean, `pylint duplicate-code` 10.00/10.
- Trace-annotate note: session executed outside Claude Code; `bobp trace-annotate` does not cover this runtime.

---

## Phase 1 Scenarios: Prompt Parser & Hardened Single-Model Adapters

### UAT-P1-01: Prompt trigger truth table and 50k-char linear-time parsing

- **Linked criterion:** `STORY-NDOCK-11` AC1, AC2, AC4; `ARCH_SPRINT4.md` §5.1; `SEC-010` (linear-time `_PROMPT_RE`)
- **Preconditions and data:** Pure `nerd_dock.prompt_command.parse_command` against all 18 rows of `ARCH_SPRINT4.md` §5.1 plus en-dash, empty string, trailing whitespace, and 50,000-character non-trigger/trigger strings.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_prompt_command.py::test_parse_command_truth_table` (29 parametrized inputs) and `test_parse_command_linear_time_on_50k_char_non_triggers` (5 × 50k-char cases under `signal.alarm(1)`).
  2. Inspect `nerd_dock/prompt_command.py` `_PROMPT_RE` for anchored linear-time structure without nested quantifiers.
- **Expected observable outcome:** All trigger variants (`prompt ...`, `Prompt,`, `Prompt:`, `Prompt.`, `Prompt;`, `prompt - `, `prompt —`, `prompt—`, en-dash, leading whitespace/newline, `-5 + 10`, quoted body) return `ParsedCommand(PROMPT, <stripped body>)`; bare triggers (`prompt`, `Prompt.`, `Prompt,`, `  prompt:  `, `prompt - `) return `ParsedCommand(PROMPT, "")`; non-triggers (`prompt-based`, `prompt-engineering`, `prompt.py`, `prompt_text`, `promptly`/`prompting`/`prompted`/`prompts`, mid-sentence `prompt`, ordinary text, empty string) return `ParsedCommand(CLEANUP, raw_text)` unchanged; all 50k-char inputs finish in < 1 s.
- **Actual outcome:** All 29 truth-table cases and all 5 50k-char alarm-guarded cases passed (`prompt_command.py` 100% coverage).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_prompt_command.py` (43 passed in module); `nerd_dock/prompt_command.py:32-39,66-71`.

### UAT-P1-02: Mode-aware instructions, context/rules exclusion, fail-loud `names.txt`, and fail-closed `mode`/control-char validation

- **Linked criterion:** `STORY-NDOCK-11` AC5, AC6; `STORY-NDOCK-14` AC4; `ARCH_SPRINT4.md` §5.2; `SEC-010` (#1)
- **Preconditions and data:** Isolated `tmp_path` patching `nerd_dock.rules_file.RULES_FILE` and `nerd_dock.names.NAMES_FILE` (unreadable directory, valid names, non-UTF-8 bytes, 4,001-char file); invalid modes (`""`, `"PROMPT"`, `"eval"`, `None`); control characters (`\x00`, `\x07`, `\x1b`, `\x7f`, `\x80`, `\x9b`, `\x9f`), whitespace (`\n`, `\t`, `\r`), empty/whitespace, and >64,000-char responses.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_prompt_command.py` (`test_prompt_instructions_is_static_and_tool_less`, `test_invalid_mode_fails_closed`, `test_instructions_excludes_rules_file_in_prompt_mode`, `test_request_text_in_prompt_mode_ignores_context_and_uses_names`, `test_request_text_in_prompt_mode_fails_loud_on_bad_names`, `test_validated_text_rejects_c0_del_and_c1_controls`, `test_validated_text_allows_whitespace_and_unicode_and_uses_mode_labels`) and `tests/test_names.py`.
  2. Run isolated Python probe calling `cleanup.request_text("explain TCP", "ctx", PROMPT)` with non-UTF-8 `names.txt` and 4,001-char `names.txt`.
- **Expected observable outcome:** `PROMPT` mode uses static `PROMPT_INSTRUCTIONS` without reading `rules.txt`, ignores `context`, includes valid `names.txt` as JSON spelling reference data, fails loud with `CleanupError` on unreadable/non-UTF-8/>4,000-char `names.txt`; invalid `mode` raises `ValueError("Unknown mode: ...")` across `validate_mode`, `instructions`, `request_text`, and `validated_text`; `validated_text` rejects C0 (other than `\n\t\r`), DEL (`0x7F`), and C1 (`0x80`–`0x9F`) controls, empty output, and >64,000 chars using mode-specific `"Prompt ..."` / `"Cleanup ..."` messages.
- **Actual outcome:** All unit tests passed. Isolated probe raised `CleanupError` for both non-UTF-8 (`is not UTF-8 text. Original text kept.`) and 4,001-char (`is over 4000 characters; shorten it. Original text kept.`) `names.txt` in `PROMPT` mode.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_prompt_command.py:93-165`, `tests/test_names.py`, `nerd_dock/cleanup.py:53-57,118-164`, and isolated probe output. Non-blocking note: `test_prompt_command.py` covers unreadable `names.txt` directly while non-UTF-8 and oversize `known_names()` paths are covered in `tests/test_names.py` and verified in prompt mode via probe.

### UAT-P1-03: `ModelChoice` prompt mode forwarding and fail-closed validation

- **Linked criterion:** `STORY-NDOCK-11` AC1; `ARCH_SPRINT4.md` §5.3 (`ADR-0014`); `SEC-010` (#1)
- **Preconditions and data:** Mock cleaners (`Gemini`, `Claude`, `Codex`) with isolated temp `cleanup-model` path.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_model_choice.py::TestModelChoice::test_forwards_prompt_mode_and_rejects_unknown_mode`.
- **Expected observable outcome:** `ModelChoice.clean(text, ctx, mode=PROMPT)` forwards `mode=PROMPT` to the selected cleaner; `mode=CLEANUP` preserves backwards-compatible `clean(text, ctx)` call (compatible with `FirstCleaner`/`BestCleaner` until Phase 2); invalid mode raises `ValueError`.
- **Actual outcome:** Passed as expected (`nerd_dock/model_choice.py` 93% coverage).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_model_choice.py:33-45`, `nerd_dock/model_choice.py:51-56`.

### UAT-P1-04: Codex adapter prompt dispatch, per-thread isolation, and `SEC-009` hardening (unit + offline real-binary `config/read` probe)

- **Linked criterion:** `STORY-NDOCK-11` AC1, AC5, AC6; `STORY-NDOCK-14` AC1, AC2, AC4; `SEC-009`
- **Preconditions and data:** Scripted `AcpConnection` unit tests in `tests/test_codex_server.py`; plus real installed `/var/home/drusifer/.local/bin/codex` (`codex-cli 0.174.0`) launched offline in an isolated temporary `CODEX_HOME` containing synthetic `config.toml` (`developer_instructions = "SECRET_DEV_INSTR"` and `[mcp_servers.synthetic_srv]`) and `AGENTS.md` (`SECRET_AGENTS_MD`), zero network calls.
- **Steps:**
  1. Run `bobp make test` executing all 8 tests in `tests/test_codex_server.py`.
  2. Launch offline `codex` with `codex_server.server_arguments()` against the isolated synthetic `CODEX_HOME`, complete `initialize`/`initialized`, query `config/read`, and assert every `SEC-009` config override, MCP disable, and all 18 `DISABLED` feature flags evaluate to disabled/empty/false.
- **Expected observable outcome:**
  - `server_arguments()` includes all 18 `DISABLED` features (including the 8 `SEC-009` additions: `view_image`, `sleep_tool`, `remote_plugin`, `browser_use_external`, `in_app_browser`, `in_app_local_automation`, `skill_mcp_dependency_install`, `tool_call_mcp_elicitation`), all 7 `SEC-009` `-c` overrides plus `web_search="disabled"`, and configured MCP server disables.
  - Alternating `PROMPT` and `CLEANUP` sends per-thread `baseInstructions=instructions(mode)`, `developerInstructions=""`, `approvalsReviewer="user"`, `ephemeral=True`, and excludes field context in `PROMPT` mode.
  - `_collect()` rejects server-initiated JSON-RPC requests (`"id" in message`), ignores mismatched/missing `threadId` notifications, and enforces cumulative `MAX_BYTES` cap across turn messages, killing/resetting the server on violation.
  - `clean()` pre-validates `mode` and `request_text()` before `_start()` and bounds `_io_lock.acquire()` to the deadline.
  - Offline real `codex app-server` `config/read` returns `developer_instructions=""`, `project_doc_max_bytes=0`, `history.persistence="none"`, `web_search="disabled"`, all 4 `include_*_instructions`/`include_environment_context` `False`, `mcp_servers.synthetic_srv.enabled=False`, and all 18 `DISABLED` features `False`.
- **Actual outcome:** All 8 unit tests passed and all offline `codex app-server` `config/read` assertions passed on `codex-cli 0.174.0` with zero network calls.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_codex_server.py:64-193`, `nerd_dock/codex_server.py:33-91,155-236`, and offline `codex-cli 0.174.0` `config/read` probe run 2026-12-08.

### UAT-P1-05: Gemini (`AgyCleaner`) mode-switch warm reset, same-mode warm reuse, and `SEC-010` #6 pre-validation

- **Linked criterion:** `STORY-NDOCK-11` AC1, AC5, AC6; `STORY-NDOCK-14` AC1, AC2, AC4; `ARCH_SPRINT4.md` §4 Flow 3; `SEC-010` (#6)
- **Preconditions and data:** Fake `agy` ACP CLI script in `tmp_path` recording PID, `.agents/agents/cleanup.md` profile contents, and `session/prompt` payloads; isolated `names.txt`; offline `agy acp --help` (`agy 1.5.24`) flag check.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_acp_cleanup.py` (including `test_mode_switch_restarts_agy_with_mode_profile_and_keeps_same_mode_warm` and `test_reset_clears_profile_and_invalid_inputs_do_not_touch_warm_agy`) and `tests/test_cleanup.py`.
  2. Run offline `agy acp --help` to confirm CLI flag compatibility.
- **Expected observable outcome:** `CLEANUP` → `PROMPT` restarts `agy` with a new PID, new temp workspace, `"Text-only question answering"` profile + `PROMPT_INSTRUCTIONS`, and prompt body excluding field context; back-to-back `PROMPT` → `PROMPT` reuses the warm PID with fresh ACP sessions; `PROMPT` → `CLEANUP` restarts back to `"Text-only proofreading"`; invalid `names.txt` or invalid `mode` fails before touching the warm process; `_reset()` clears `_profile = ""`; `_Reply` continues rejecting tool calls, subagent updates, and server-initiated requests.
- **Actual outcome:** All 5 tests in `tests/test_acp_cleanup.py` and 22 passed / 1 skipped in `tests/test_cleanup.py` passed (`nerd_dock/cleanup.py` 95% coverage); `agy acp --help` (`1.5.24`) confirmed `--agent`, `--include-default-customizations`, `--app-data-dir`, and `--log-file`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_acp_cleanup.py:99-183`, `nerd_dock/cleanup.py:60-82,278-288,302-319,375-396,416-466`.

### UAT-P1-06: Claude adapter prompt mode, `--permission-prompts none`, pre-validation, and bounded stdout process-group kill (`SEC-010` #3)

- **Linked criterion:** `STORY-NDOCK-11` AC1, AC5, AC6; `STORY-NDOCK-14` AC1, AC2, AC4; `SEC-010` (#3)
- **Preconditions and data:** Fake `claude` script in `tmp_path` (including grandchild sentinel process for overflow kill verification); isolated `names.txt`; offline `claude --help` (`2.1.336`) check.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_other_models.py` (4 tests) and `tests/test_comparison.py::TestCliCleaners`.
  2. Run offline `claude --help` check asserting all flags in `ClaudeCleaner._arguments()` are recognized by the installed binary.
- **Expected observable outcome:** `ClaudeCleaner.clean(..., mode=PROMPT)` passes `--permission-prompts none`, `--safe-mode`, `--tools ""`, `--strict-mcp-config`, `--setting-sources ""`, `--no-session-persistence`, `--disable-slash-commands`, and `--system-prompt PROMPT_INSTRUCTIONS`, sends `User prompt:\n...` on stdin without field context; invalid `mode` and unreadable `names.txt` fail before spawning `Popen`; stdout exceeding `MAX_CLI_BYTES` kills the child process group (grandchild sentinel never created) and raises `CleanupError` (`"Prompt response was too large."`); timeout kills process group and raises `"Timed out."`.
- **Actual outcome:** All 4 tests in `tests/test_other_models.py` and `TestCliCleaners` in `tests/test_comparison.py` passed (`nerd_dock/other_models.py` 83% coverage); real `claude --help` (`2.1.336`) confirmed all 9 CLI flags including `--permission-prompts`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_other_models.py:30-118`, `tests/test_comparison.py:112-129`, `nerd_dock/other_models.py:47-212`, and offline `claude --help` probe.

### UAT-P1-07: Inkling adapter prompt mode, tool-less payload, pre-validation, and `OPENAI_LOG` clamp (`SEC-010` #2)

- **Linked criterion:** `STORY-NDOCK-11` AC1, AC5, AC6; `STORY-NDOCK-14` AC1, AC4, AC5; `SEC-010` (#2)
- **Preconditions and data:** Mocked OpenAI client and isolated `names.txt`; environment patched with `OPENAI_LOG=debug` and `logging.getLogger("openai")` set to `DEBUG`.
- **Steps:**
  1. Run `bobp make test` executing all 8 tests in `tests/test_tinker_cleanup.py`.
- **Expected observable outcome:** `InklingCleaner.clean(..., mode=PROMPT)` sends `PROMPT_INSTRUCTIONS` as system message and `User prompt:\n...` without field context or `tools`; invalid `mode` and bad `names.txt` raise before `_connect()`; `_create()` clamps `logging.getLogger("openai")` to `logging.WARNING` even when `OPENAI_LOG=debug`.
- **Actual outcome:** All 8 tests in `tests/test_tinker_cleanup.py` passed (`nerd_dock/tinker_cleanup.py` 91% coverage).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tinker_cleanup.py:68-110`, `nerd_dock/tinker_cleanup.py:40-98`.

---

## Phase 2 Scenarios: Multi-Model Orchestrators (`First`, `Best (Jev)`) & `Compare models`

### UAT-P2-01: `First` parallel prompt race, context stripping, `(text, mode)` cache keying, timeout/error handling, `cancel()` memory clear, and metadata-only logs

- **Linked criterion:** `STORY-NDOCK-13` AC1; `STORY-NDOCK-14` AC4, AC5; `ARCH_SPRINT4.md` §4 Flow 2, §5.3–5.4; `SEC-010` (#1, #5)
- **Preconditions and data:** Mock cleaners (fast, slow, broken) and isolated temp `ModelSwitches` in `tests/test_first_cleanup.py` plus isolated timeout probe (`limit=0.05`).
- **Steps:**
  1. Run `bobp make test` executing all 9 tests in `tests/test_first_cleanup.py` (including `test_prompt_mode_forwards_mode_omits_context_keys_cache_and_logs_metadata`, `test_prompt_mode_no_answer_uses_prompt_wording_and_rejects_invalid_mode`, `test_cancel_clears_cached_prompt_and_candidates`, and `test_a_quick_failure_does_not_win`).
  2. Run isolated probe exercising `FirstCleaner.clean("explain TCP", "ctx", mode=PROMPT)` with `limit=0.05` on a blocked model to verify prompt-mode timeout error wording.
- **Expected observable outcome:** `FirstCleaner.clean(..., mode=PROMPT)` forwards `mode=PROMPT` and empty context `""` to every checked available cleaner; returns the first valid stripped answer with verdict `"{name} was first back ({s:.2f}s)."`; skips failed models; keys `_latest` by `(text, mode)` so `candidates(text, CLEANUP)` returns `()` while `candidates(text, PROMPT)` returns the race snapshot; logs `mode=prompt` without prompt/context/answer text; raises `CleanupError("No model returned an answer. Original text kept.")` on all-failed or group timeout; rejects invalid `mode` with `ValueError`; `cancel()` clears `self._latest` to `None` (`SEC-010` #5).
- **Actual outcome:** All 9 unit tests in `tests/test_first_cleanup.py` passed (`first_cleanup.py` 100% coverage, `model_race.py` 99% coverage) and the isolated prompt-timeout probe raised exact `CleanupError("No model returned an answer. Original text kept.")`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_first_cleanup.py:75-113`, `nerd_dock/first_cleanup.py:23-51`, `nerd_dock/model_race.py:16-24,44-79,114-125`, and isolated timeout probe run 2026-12-08.

### UAT-P2-02: `Best (Jev)` & `JevJudge` prompt-mode judging, 1-distinct-answer skip, loud Jev failure, fail-closed `mode` validation, and `cancel()` memory clear

- **Linked criterion:** `STORY-NDOCK-13` AC2, AC3; `STORY-NDOCK-14` AC2, AC4, AC5; `ARCH_SPRINT4.md` §4 Flow 2, §5.2–5.4; `SEC-010` (#1, #5)
- **Preconditions and data:** Mock cleaners, mocked `JevJudge` / `TypeSafeClient`, isolated temp `ModelSwitches` (valid + unreadable directory), and isolated temp non-UTF-8 `names.txt`.
- **Steps:**
  1. Run `bobp make test` executing all 29 tests in `tests/test_best_cleanup.py` (including `TestBestCleaner` prompt-mode tests, `TestJevJudge` prompt/invalid-mode/names tests, and `TestCleanupModeWithBest`).
  2. Run isolated probe covering: (a) unreadable `models-off` and non-UTF-8 `names.txt` in `PROMPT` mode (asserting zero model/Jev calls and fail-loud `CleanupError`), (b) `JevJudge.pick(..., mode=PROMPT)` API `TimeoutError` containing secret text (asserting metadata-only `mode=prompt` log and sanitized `CleanupError("Jev failed (TimeoutError). Original text kept.")`), and (c) `BestCleaner` + `Comparison` on Jev failure (asserting loud error without substitution and `not scored` plain boxes).
- **Expected observable outcome:**
  - `BestCleaner.clean(..., mode=PROMPT)` strips field context (`""`), forwards `mode=PROMPT` to all checked cleaners and `JevJudge.pick`, keys `_latest` by `(text, mode)`, logs `mode=prompt` metadata only across `best_cleanup` and `model_race`, and clears `self._latest` plus cancels the judge in `cancel()` (`SEC-010` #5).
  - With ≥2 distinct answers, `JevJudge.pick(..., mode=PROMPT)` sends `PROMPT_QUESTION`, unnamed `candidate_1..N`, and `state={"prompt": text, "speakers_names_and_terms": known_names()}` — never reading `rules.txt` and excluding `editing_rules`, `context_already_in_field`, and `transcript`.
  - With 1 distinct answer, Jev is not called, verdict is `"Only one distinct answer ({names}); Jev was not asked."`, and candidates carry `note="Jev not asked"`.
  - On Jev failure/timeout, `CleanupError` propagates loudly with zero silent substitution, candidates carry `note="not scored"` and no star/score, and logs contain error type + `mode=prompt` only.
  - On 0 valid answers, raises `CleanupError("No model returned an answer. Original text kept.")`; on invalid `names.txt` or unreadable `models-off`, fails loud before contacting any model or Jev; on invalid `mode`, `JevJudge.pick`, `BestCleaner.clean`/`candidates`, and `Race` fail closed with `ValueError` (`SEC-010` #1).
- **Actual outcome:** All 29 unit tests in `tests/test_best_cleanup.py` passed (`best_cleanup.py` 100%, `jev_judge.py` 100% coverage) and all isolated probes passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_best_cleanup.py:141-208,328-371`, `nerd_dock/best_cleanup.py:43-131`, `nerd_dock/jev_judge.py:30-38,64-108`, and isolated probe run 2026-12-08.

### UAT-P2-03: `Compare models` prompt execution (zero duplicate calls, plain `SAME` runs, O(1) cached boxes, star/score/error/click-to-choose)

- **Linked criterion:** `STORY-NDOCK-13` AC4, AC5; `ARCH_SPRINT4.md` §3, §4 Flow 2, §5.3 (`ADR-0014`, `ADR-0015`)
- **Preconditions and data:** Mock cleaners and `FirstCleaner`/`BestCleaner` groups wired into `Comparison` in isolated temp dirs; real GTK 4 `ComparePane` widget probe on desktop display (no window presentation).
- **Steps:**
  1. Run `bobp make test` executing `tests/test_comparison.py` (11 tests), `tests/test_first_cleanup.py::TestFirstCleaner::test_prompt_mode_first_and_compare_runs_each_model_once_with_plain_boxes`, `tests/test_best_cleanup.py::TestComparisonBoxes::test_best_prompt_mode_scores_plain_boxes_without_duplicate_calls`, and `tests/test_cleanup_window.py` (11 tests).
  2. Run isolated GTK `ComparePane` probe passing prompt `Result` boxes (`diff=((SAME, "Line 1\nLine 2"),)`), inspecting every character in `Gtk.TextBuffer` for zero `ADDED`/`REMOVED` tags, emitting click-to-choose, verifying green `CHOSEN` CSS outline, verifying drag-selection suppresses choose, and clicking the copy button.
- **Expected observable outcome:** Under `First` + Compare and `Best (Jev)` + Compare, `Comparison._others()` is empty (`jobs == []`) so each checked model runs at most once with `context=""` and `mode=PROMPT`; under single-model + Compare, each other checked model runs once with `context=""` and `mode=PROMPT`; `changes()` is never called in prompt mode; completed prompt boxes hold `((SAME, answer.strip()),)` with no `"No changes"` label even when answer equals prompt; repeat `comparison.results` polls hit `_cached_box` in O(1); `Best` boxes show star + `Jev NN%` and `First` winner shows star; failed models show sanitized error with `diff=()`; invalid `mode` raises `ValueError` even when disabled; `ComparePane` renders plain untagged text, click-to-choose picks plain text + marks `CHOSEN`, drag-selection does not choose, and copy button copies plain text.
- **Actual outcome:** All unit tests passed (`comparison.py` 94%, `compare_pane.py` 100%, `diff_view.py` 100% coverage) and the real-GTK `ComparePane` prompt probe passed (`GTK ComparePane prompt probe: OK`).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_comparison.py:79-106,139-186`, `tests/test_first_cleanup.py:145-178`, `tests/test_best_cleanup.py:261-277`, `nerd_dock/comparison.py:29-76,192-269`, and real-GTK `ComparePane` probe run 2026-12-08.

### UAT-P2-04: `ModelChoice.clean()` unconditional `mode` forwarding and validation

- **Linked criterion:** `STORY-NDOCK-11` AC1; `STORY-NDOCK-13` AC1–AC3; `ARCH_SPRINT4.md` §5.3 (`ADR-0014`); `SEC-010` (#1)
- **Preconditions and data:** Mock cleaners (`Gemini`, `Claude`, `Codex`) and `BestCleaner` via `ModelChoice` in isolated temp dir.
- **Steps:**
  1. Run `bobp make test` executing `tests/test_model_choice.py` (2 tests) and `tests/test_best_cleanup.py::TestCleanupModeWithBest` (2 tests).
  2. Inspect `nerd_dock/model_choice.py:51-53`.
- **Expected observable outcome:** `ModelChoice.clean(text, context, mode=mode)` validates `mode` via `validate_mode(mode)` and unconditionally forwards `mode=validated` to `self.cleaners[self.selected].clean(text, context, mode=validated)` for both `CLEANUP` and `PROMPT`, raising `ValueError` on unknown mode.
- **Actual outcome:** Both `CLEANUP` and `PROMPT` forwarding, invalid-mode rejection, and `ModelChoice` wrapping `BestCleaner` passed (`model_choice.py` 92% coverage).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_model_choice.py:33-46`, `tests/test_best_cleanup.py:373-408`, `nerd_dock/model_choice.py:51-53`.

---

## Phase 3 Scenarios: Session Orchestration, Window/Output UX & User Documentation

### UAT-P3-01: End-to-end `CleanupMode` prompt orchestration, bare-trigger skip, copy invariants, multi-model/Compare cache sharing, and `finish()` complexity

- **Linked criterion:** `STORY-NDOCK-11` AC1–AC6; `STORY-NDOCK-12` AC1–AC6; `STORY-NDOCK-13` AC1–AC5; `STORY-NDOCK-14` AC5; `ARCH_SPRINT4.md` §3, §4 Flows 1–2/4, §5.4; Smith Gate 2 Note #2
- **Preconditions and data:** Mock/scripted single cleaners, `FirstCleaner`, `BestCleaner`, `JevJudge`, `Comparison`, `ModelChoice`, `ModelSwitches`, and fake IBus entry tokens in isolated `tmp_path` directories (`tests/test_cleanup_mode.py` + isolated Phase 3 integration probe with broken `names.txt`, 1-distinct-answer Jev skip, and Jev timeout).
- **Steps:**
  1. Run `bobp make test` executing all 44 tests in `tests/test_cleanup_mode.py` (including prompt happy path, identical-echo `_accept`, moved-on `_keep_aside` with answer / identical echo / empty answer, unavailable delivery recovery, bare `prompt` variants, Cleanup off, non-trigger words, unexpected error sanitization, `Comparison` + `choose()` input/mode sharing, queued prompt behind busy cleanup, `BestCleaner` + `Comparison` zero-duplicate cache hit, and metadata-only `mode=%s` logging).
  2. Run `bobp make lint` verifying `CleanupMode.finish` radon grade < C and zero lint/bandit/vulture/duplicate-code issues.
  3. Run isolated Phase 3 integration probe verifying: (a) `CleanupMode` + `FirstCleaner` + `Comparison` zero duplicate calls, prompt verdict, plain `SAME` boxes with star; (b) `CleanupMode` + `BestCleaner` + `Comparison` 1-distinct-answer Jev skip and loud Jev failure (`not scored`, no star, no silent substitution); (c) bare `prompt` with non-UTF-8 `names.txt` skipping cleanly without reading `names.txt` or calling models, while non-bare prompt fails loud with `names.txt` error and zero model calls.
- **Expected observable outcome:**
  - Prompt trigger strips leading `prompt` + separator, passes `context=""` and `mode=PROMPT` identically to primary cleaner and `Comparison` (`session.input_text`), sets `self.mode = PROMPT` and `self.status = "Evaluating prompt…"`, inserts trimmed answer once (`replace_passage`), sets `self.diff = ()`, updates `Transcript`, plays `on_applied`, and shows `"Answer inserted."` (never `"No edits needed."` in `_accept` or `_keep_aside`, even on identical echo or empty answer — Smith Gate 2 Note #2).
  - Bare `prompt` (`prompt`, `Prompt.`, `Prompt,`, `  prompt:  `) skips LLM, Jev, `Comparison`, and `names.txt` read; invalidates preview once; sets `self.error = "No prompt text followed 'prompt'. Original text kept."`; plays `on_failed`.
  - Cleanup off commits `"prompt ..."` immediately with zero model calls; non-triggers (`prompt-based`, `promptly`) stay in `CLEANUP` mode with field context intact.
  - Unavailable preedit invalidates preview once, stores trimmed answer in `self.result` and `Transcript`, keeps `self.diff = ()`, sets `self.error = "Original text kept. The answer is in Output text."`, and plays `on_failed`.
  - Moved-on quiet recovery updates `Transcript` and status (`"You had moved on: the answer is in Output text."`) with no error, no `self.result`, no sound, and no field edit.
  - Queued prompt behind busy cleanup reflects `mode=PROMPT` and `"Evaluating prompt…"` immediately; `choose()` copies prompt answer wording and blocks late arrivals from overwriting; unexpected exceptions sanitize to `"Prompt failed. Check the model's sign-in; original text kept."`.
  - `BestCleaner`/`FirstCleaner` + `Comparison` call each checked model once with `session.input_text` and hit cache (`candidates(text, PROMPT)`).
  - Every `cleanup_mode` passage log includes `mode=%s` with zero prompt/answer/credential text; `CleanupMode.finish` radon grade is ≤ B.
- **Actual outcome:** All 44 tests in `tests/test_cleanup_mode.py` passed (`cleanup_mode.py` 94% coverage); `CleanupMode.finish` measured radon **B (9)** (all methods in `cleanup_mode.py` ≤ B); isolated integration probe printed `PHASE 3 ISOLATED INTEGRATION PROBE: ALL OK`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_cleanup_mode.py:370-751`, `nerd_dock/cleanup_mode.py:20-39,222-489`, `bobp make lint` radon report (`CleanupMode.finish - B (9)`), and isolated Phase 3 integration probe run 2026-12-08.

### UAT-P3-02: Private-field short-circuit, sticky `sensitive` drain guard, overflow/stream-error ordering, and Quit `_results`/memory clearing (`SEC-010` #4)

- **Linked criterion:** `STORY-NDOCK-12` AC5, AC6; `STORY-NDOCK-14` AC3, AC4, AC5; `SEC-010` (#4, #5)
- **Preconditions and data:** Mock entry tokens with sticky `token.sensitive = True` (while live `private_field = False`), live `private_field = True` at `finish()` after partial drain, >32,000-char prompt dictation, `failed=True` stream error, and completed worker payload queued in `CleanupMode._results` before `shutdown()`.
- **Steps:**
  1. Run `bobp make test` executing `test_private_field_short_circuits_before_prompt_parsing_and_clears_transcript`, `test_overflow_and_stream_error_short_circuit_before_prompt_parsing`, `test_shutdown_drains_unread_results_and_resets_mode`, `test_quit_ignores_late_result`, and `test_cancel_failure_still_finalizes_preview_and_releases_word_producers` in `tests/test_cleanup_mode.py`, plus `tests/test_app_lifecycle.py` (8 tests).
  2. Verify via isolated integration probe that `CleanupMode.shutdown()` cancels `FirstCleaner`/`BestCleaner` (`_latest is None`) and clears `transcript`, `result`, `diff`, and `mode`.
- **Expected observable outcome:**
  - Private field, overflow (>32,000 chars), and stream error short-circuit in `_skip_reason()` before `parse_command()`, so `session.mode` stays `CLEANUP` and logs record `mode=cleanup` (never leaking whether `prompt` was spoken) with zero LLM/Jev calls.
  - `drain()` checks both sticky `session.token.sensitive` AND live `entry.private_field` via `_is_private(session)`, preventing trailing password-field words from entering `self.transcript`; `_skip_session()` calls `self.transcript.clear()` when `reason == "sensitive"`.
  - `shutdown()` drains `self._results` via `_drain_results()`, resets `self.mode = CLEANUP`, `self.result = ""`, `self.diff = ()`, clears `self.transcript`, cancels `comparison` and `_cleaner` (clearing `_latest`), and invalidates any active preview once in `finally`.
- **Actual outcome:** All security/lifecycle unit tests in `tests/test_cleanup_mode.py` and `tests/test_app_lifecycle.py` passed, and isolated probe confirmed `first._latest is None`, `best._latest is None`, and cleared `CleanupMode` state on `shutdown()`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_cleanup_mode.py:594-694`, `tests/test_app_lifecycle.py:211-241`, `nerd_dock/cleanup_mode.py:178-196,222-255,462-489`, and isolated probe run 2026-12-08.

### UAT-P3-03: GTK `TranscriptView`, `NerdDockWindow`, and `NerdDockApp` prompt UX, compact 420×840 fit, and Compare interaction (Smith Gate 2 Notes #1–#3)

- **Linked criterion:** `STORY-NDOCK-12` AC1–AC4; `STORY-NDOCK-13` AC4, AC5; `ARCH_SPRINT4.md` §3, §5.4; Smith Gate 2 Notes #1 & #3
- **Preconditions and data:** Real GTK 4 / libadwaita display session executing `tests/test_cleanup_window.py` (14 real-GTK tests, 0 skipped) and `tests/test_app_lifecycle.py::TestCleanupNotices::test_refresh_forwards_prompt_mode_to_window`.
- **Steps:**
  1. Run `bobp make test` executing all 14 tests in `tests/test_cleanup_window.py` — specifically `test_settings_and_quit_fit_default_window_without_scrolling`, `test_prompt_mode_status_copy_answer_button_and_subtitle`, `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`, and `test_compare_prompt_boxes_render_plain_text_and_choose_without_dragging` — and all 8 tests in `tests/test_app_lifecycle.py`.
  2. Inspect `nerd_dock/transcript_view.py:39-60`, `nerd_dock/window.py:61-65,201-224`, and `nerd_dock/app.py:156-166`.
- **Expected observable outcome:**
  - `TranscriptView.show_text` guards live append with `bool(self._shown) and text.startswith(self._shown)` (Smith Gate 2 Note #1): initial multi-line text from empty and full multi-line replacement scroll to top (`vadj.get_value() == 0.0`, line 1), while incremental live word appends scroll to bottom (`vadj.get_value() > 0.0`) and preserve selection.
  - `NerdDockWindow._cleanup_row` subtitle reads `"Correct grammar after stopping, or start with 'prompt'."` and all default controls (`app.hold-to-talk`, `app.cleanup`, `app.quit`) fit within default 420×840 bounds without scrolling (`test_settings_and_quit_fit_default_window_without_scrolling`).
  - `NerdDockWindow.show_cleanup(..., prompt_mode=True)` displays `"Evaluating prompt…"` while `processing=True`, toggles recovery button label between `"Copy answer"` (`prompt_mode=True`) and `"Copy cleaned text"` (`prompt_mode=False`), copies the answer on click, and hides `_diff_scroll` when `diff == ()`.
  - `NerdDockApp._refresh()` forwards `prompt_mode=getattr(self._cleanup, "mode", None) == PROMPT` to `window.show_cleanup(...)`.
  - Compare prompt boxes render plain untagged multi-line text, pick on click without dragging, and ignore clicks when text is selected.
- **Actual outcome:** All 14 real-GTK tests in `tests/test_cleanup_window.py` (`window.py` 98%, `transcript_view.py` 97% coverage) and all 8 tests in `tests/test_app_lifecycle.py` passed with zero skips.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_cleanup_window.py:42-66,203-326`, `tests/test_app_lifecycle.py:70-91`, `nerd_dock/transcript_view.py:39-60`, `nerd_dock/window.py:61-65,201-224`, `nerd_dock/app.py:15,156-166`.

### UAT-P3-04: `docs/USER_GUIDE.md` accuracy, field-context exclusion rationale, and `SEC-010` #7 disclosures

- **Linked criterion:** `STORY-NDOCK-11`–`STORY-NDOCK-14`; `ARCH_SPRINT4.md` §3; Smith Gate 2 Note #3; `SEC-010` (#7)
- **Preconditions and data:** `docs/USER_GUIDE.md` inspected line-by-line against `nerd_dock/prompt_command.py`, `nerd_dock/cleanup.py`, `nerd_dock/cleanup_mode.py`, `nerd_dock/window.py`, `ARCH_SPRINT4.md`, Smith Gate 2 Note #3, and `SEC-010` #7.
- **Steps:**
  1. Inspect `docs/USER_GUIDE.md` sections **Output text** (lines 51–58), **Prompt command** (lines 168–225), **Context from the text box** (lines 338–345), **Text handling** (lines 374–399), and **Troubleshooting** (lines 444–446).
  2. Cross-check trigger/non-trigger examples, excluded inputs, multi-model/Compare behavior, and security disclosures against implementation.
- **Expected observable outcome:**
  - Accurately documents trigger (`prompt` + separator punctuation/space, case-insensitive, stripped), non-triggers (hyphenated compounds, filenames, identifiers, prefix words, mid-sentence, Cleanup off), and bare `prompt` skip behavior.
  - Explicitly states *that* and *why* focused-field text is never read or sent in prompt mode (preventing unrelated distractions and indirect prompt injection — Smith Gate 2 Note #3), that `rules.txt`/cleanup rubric are excluded, and that `names.txt` is included with fail-loud validation.
  - Accurately documents single-turn tool-less execution, `agy` warm restart on mode switch, `Evaluating prompt…` / `Answer inserted.` / `Copy answer` / line-1 **Output text** / private-field skip, and **First** / **Best (Jev)** / **Compare models** prompt behavior.
  - Includes both `SEC-010` #7 disclosures: (a) multi-line prompt answers inserted into a focused terminal emulator may execute lines immediately on newline, and (b) `agy` temporary namespace crash residue (`~/.gemini/nerd-dock-cleanup-*`) applies to prompt passages as well as cleanup passages.
- **Actual outcome:** Every required item, example, rationale, and disclosure is present and accurate to code.
- **Verdict:** PASS
- **Evidence / issue:** `docs/USER_GUIDE.md:55-58,168-225,342-344,376-398,444-446`. Non-blocking grooming note for Task C.2 (Oracle): the pre-existing `Best (Jev)` (line 287), `First` (line 299), and `Compare models` (line 348) paragraphs mention "field context" generally for cleanup, while lines 189–193, 220, 342–344, and 376–377 explicitly clarify field context is cleanup-only and never sent in prompt mode.

---

## Results and Handoff

- **Passed / failed / blocked (Full Sprint 4, Phases 1–3):** **15 passed** (`UAT-P1-01`..`UAT-P1-07`, `UAT-P2-01`..`UAT-P2-04`, `UAT-P3-01`..`UAT-P3-04`), **0 failed**, **0 blocked**.
- **Open issues and impact:** Zero blocking defects or acceptance gaps. Minor non-blocking observations carried forward for awareness only: (1) `tests/test_prompt_command.py` exercises unreadable `names.txt` directly while non-UTF-8 and >4,000-char `names.txt` are covered in `tests/test_names.py` and verified in prompt mode via isolated probes; (2) `nerd_dock/model_race.py:117` (`MAX_INPUT_CHARS` defensive guard) is the sole uncovered line in `model_race.py` (99% coverage; overflow is also guarded before parsing in `CleanupMode.finish`); (3) minor doc-grooming note in `docs/USER_GUIDE.md` lines 287/299/348 for Oracle (Task C.2).
- **Overall verdict (Phase 1):** **PASS** — 7/7 scenarios, 284 tests, lint/radon/security clean, offline real-binary probes clean.
- **Overall verdict (Phase 2):** **PASS** — 4/4 scenarios, 300 tests (89% cov), lint/radon/security clean, isolated multi-model & GTK `ComparePane` probes clean.
- **Overall verdict (Phase 3 & Full Sprint 4):** **PASS** — 4/4 Phase 3 scenarios (15/15 full Sprint 4 scenarios covering `STORY-NDOCK-11`..`14`, Smith Notes #1–#3, `SEC-009`, and `SEC-010` #1–#7); `325 passed, 1 skipped` (90% total coverage; real GTK layout/scroll/Compare tests green); `bobp make lint` 10.00/10 with `CleanupMode.finish` refactored to radon **B (9)** and all Sprint 4 modules ≤ B; isolated end-to-end integration probes green with zero live LLM/Jev calls or desktop disruption.
- **Handoff evidence:** Phase 1 → `@Switch *sec review phase-1`; Phase 2 → `@Switch *sec review phase-2`; Phase 3 → `@Switch *sec review phase-3` posted in `agents/CHAT.md` and recorded in `agents/trin/state.md`.

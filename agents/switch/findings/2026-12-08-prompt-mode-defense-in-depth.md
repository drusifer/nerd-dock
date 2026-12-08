# SEC-010: Prompt-mode defense-in-depth gaps across output sanitization, SDK logging, private-field drain, and Quit memory clearing

- **Severity:** Low — Each item is a narrow defense-in-depth hardening gap (C1/DEL control chars in output, `OPENAI_LOG=debug` env override, trailing password-field drain edge case, Claude permission-prompt/stdout cap, stale in-memory prompt text on Quit, and fail-closed `mode` validation) with low standalone exploitability in this single-user app, but easy to close cleanly during Sprint 4 implementation.
- **Status:** Fixed (all items #1–#7 + 50k-char `_PROMPT_RE` test verified 2026-12-08 across Phases 1–3; Phase 1: #1 partial, #2, #3, #6, 50k-char test in `reviews/2026-12-08-sprint4-phase1.md`; Phase 2: #1 complete, #5 in `reviews/2026-12-08-sprint4-phase2.md`; Phase 3: #4, #7 in `reviews/2026-12-08-sprint4-phase3.md`)
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-08 / Switch
- **Affected:** Verified across `nerd_dock/cleanup.py` (#1, #6), `nerd_dock/prompt_command.py` (#1, 50k-char `_PROMPT_RE`), `nerd_dock/tinker_cleanup.py` (#2), `nerd_dock/other_models.py` (#3), `nerd_dock/jev_judge.py` / `nerd_dock/model_race.py` / `nerd_dock/comparison.py` / `nerd_dock/model_choice.py` (#1), `nerd_dock/best_cleanup.py` / `nerd_dock/first_cleanup.py` (#1, #5), `nerd_dock/cleanup_mode.py` (#4), and `docs/USER_GUIDE.md` (#7).
- **Class / reference:** CWE-116 (Improper Encoding or Escaping of Output), CWE-532 (Insertion of Sensitive Information into Log File), CWE-226 (Sensitive Information in Resource Not Removed Before Reuse)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Switch | No open work; keep unit regression tests green across future refactors | Ongoing |

## Evidence

- **Reproduce / detect:**
  1. `nerd_dock/cleanup.py:124`: `if any(ord(char) < 32 and char not in "\n\t\r" for char in response):` rejects C0 controls (including `0x1B` ESC) but allows `0x7F` (DEL) and C1 controls (`0x80`–`0x9F`, including `0x9B` 8-bit CSI).
  2. `python3 -c 'import inspect, openai._utils._logs as l; print(inspect.getsource(l))'` confirms `openai._utils._logs.setup_logging()` sets `logging.getLogger("openai").setLevel(logging.DEBUG)` when `OPENAI_LOG=debug` is set in the environment; `nerd_dock/tinker_cleanup.py:38-46` does not clamp the `openai` logger level (unlike `nerd_dock/jev_judge.py:45`, fixed in `SEC-005`).
  3. `claude --help` confirms `--safe-mode` notes admin-managed policy settings still apply and documents `--permission-prompts none` (auto-denies anything that would prompt); `nerd_dock/other_models.py:72-87` omits `--permission-prompts none`, and line 104 calls `process.communicate(prompt, timeout=self.timeout)` with no streaming output byte limit before `validated_text()`.
  4. `nerd_dock/cleanup_mode.py:162`: `drain()` checks `getattr(self._entry, "private_field", False) is not True` (live focus) without also checking sticky `getattr(session.token, "sensitive", False)`, and `finish()` does not call `self.transcript.clear()` when `reason == "sensitive"`.
  5. `nerd_dock/best_cleanup.py:118-120` and `nerd_dock/first_cleanup.py`: `cancel()` does not clear `self._latest` (which retains prompt text and candidate responses in memory), and `nerd_dock/cleanup_mode.py:362-379` (`shutdown()`) does not drain `self._results`.
  6. `nerd_dock/cleanup.py:259-275`: `AgyCleaner._reset()` does not clear `self._instructions` (becoming `self._profile` in Sprint 4), and `clean()` calls `request_text()` after `_ready()` instead of failing fast on invalid `names.txt` before touching the warm process.
- **Observed:** All six items were directly verified in current source files and installed library/CLI inspection.
- **Confidence:** High — directly observed in source and installed `openai` / `claude 2.1.336` packages.

## Impact and Reachability

- **Scope:** Runtime, single-user desktop workstation.
- **Reachability & impact:**
  - Prompt mode produces richer, longer arbitrary LLM outputs than grammar cleanup, slightly raising the chance of C1 control bytes (`0x9B`) or large stdout bursts reaching a focused terminal or `ClaudeCleaner`.
  - If `OPENAI_LOG=debug` is exported in the user's shell, Inkling requests containing spoken prompts would be written to stdout logs (same class as closed `SEC-005`).
  - If focus leaves a password field while trailing STT words drain, trailing words could land in **Output text** (`self.transcript`) despite `token.sensitive` being `True`.
  - On Quit, `BestCleaner._latest`, `FirstCleaner._latest`, and an unread `CleanupMode._results` item can retain prompt/response strings until process exit (`STORY-NDOCK-12` AC6 requires clearing in-memory prompt/response text on quit).

## Recommendation

- **Fix:** Smallest safe changes for Neo during Sprint 4 implementation:
  1. `cleanup.py:validated_text`: reject DEL and C1 controls (`(ord(char) < 32 and char not in "\n\t\r") or 0x7F <= ord(char) <= 0x9F`). Validate `mode in (CLEANUP, PROMPT)` (raising `ValueError` on unknown values) in `instructions()`, `request_text()`, `validated_text()`, and `JevJudge.pick()`.
  2. `tinker_cleanup.py:InklingCleaner._create`: after `from openai import OpenAI`, clamp `logging.getLogger("openai").setLevel(logging.WARNING)`.
  3. `other_models.py:ClaudeCleaner`: add `"--permission-prompts", "none"` to `_arguments()`, pre-compute `request_text()` before creating temp dir/spawning, and cap stdout capture to `MAX_CLI_BYTES` (or `MAX_OUTPUT_CHARS + 1` bytes) with process-group kill on overflow.
  4. `cleanup_mode.py`: in `drain()`, guard `self.transcript.add(text)` with `not getattr(session.token, "sensitive", False) and getattr(self._entry, "private_field", False) is not True`; in `_skip_reason()` check `getattr(session.token, "sensitive", False) or getattr(self._entry, "private_field", False) is True`; on `reason == "sensitive"` call `self.transcript.clear()`; in `shutdown()`, drain `self._results`.
  5. `best_cleanup.py` / `first_cleanup.py`: clear `self._latest` inside `cancel()`.
  6. `cleanup.py:AgyCleaner`: clear `self._profile = ""` inside `_reset()`; compute `request_text(text, context, mode)` before acquiring `_io_lock` / calling `_ready()`.
  7. `docs/USER_GUIDE.md`: note that (a) multi-line prompt answers inserted into a focused terminal emulator may execute lines immediately on newline, and (b) `agy` temporary namespace crash residue (`~/.gemini/nerd-dock-cleanup-*`) applies to prompt passages just as it does to cleanup passages.
- **Verify:** Unit tests covering each item plus `bobp make test`, `bobp make lint`, and `bobp make security-scan`.
- **Alternatives rejected:** Stripping `\n` from prompt answers — rejected because multi-line answers (code, lists, paragraphs) are core to `REQ-PROMPT-1` in editors and chat apps; disclosure in `docs/USER_GUIDE.md` is the right balance.

## Risk Acceptance

Not accepted.

Severity: Low | Verdict: No blocking findings | Owner: Switch

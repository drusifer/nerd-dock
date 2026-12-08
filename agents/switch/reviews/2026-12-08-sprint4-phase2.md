# Security Review: Sprint 4 Phase 2 — Multi-Model Orchestrators & Compare Models (Gate 5a)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-08 / Switch
- **Target and version:** Uncommitted Sprint 4 Phase 2 diff over `4f139b5` (`main`) — `nerd_dock/model_race.py`, `nerd_dock/first_cleanup.py`, `nerd_dock/jev_judge.py`, `nerd_dock/best_cleanup.py`, `nerd_dock/model_choice.py`, `nerd_dock/comparison.py`, and Phase 2 unit tests (`tests/test_first_cleanup.py`, `tests/test_best_cleanup.py`, `tests/test_comparison.py`, `tests/test_model_choice.py`)
- **Assurance level:** L2 standard — propagates prompt-mode dispatch across parallel model orchestration (`First`, `Best (Jev)`), remote LLM judging (`JevJudge`), and side-by-side comparison (`Comparison`), handling prompt/candidate data across trust boundaries and in-memory caches
- **Findings:** 0 new (Critical 0, High 0, Medium 0, Low 0, Info 0); 1 further remediated & open for Phase 3 (`SEC-010` Low — items #1 complete and #5 verified; #4 and #7 remain open for Phase 3); 2 pre-existing open Low (`SEC-007`, `SEC-008`)
- **Related work:** `reviews/2026-12-08-sprint4-design.md` (Gate 2b), `reviews/2026-12-08-sprint4-phase1.md` (Phase 1 Gate 5a), `SEC-010` (Open — Phases 1–2 items verified), `docs/sprints/ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, `docs/sprints/UAT_PLAN_SPRINT4.md` (Phase 2 PASS)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Perform Phase 2 code review (`*lead review phase-2`, Task 2.5) against `ARCH_SPRINT4.md`, `ADR-0014`, and `ADR-0015` | Immediate next step |
| Neo | Complete remaining `SEC-010` items in Phase 3 (#4 `CleanupMode` sticky `sensitive` drain/clear & Quit `_results` drain; #7 `docs/USER_GUIDE.md` terminal-newline & `agy` crash-residue disclosures) | Phase 3 implementation (Tasks 3.1, 3.3) |
| Switch | Verify remaining `SEC-010` items (#4, #7), SEC-004 invariant, and Phase 3 diff, and close `SEC-010` | Phase 3 Gate 5a (Task 3.5) |

## Scope and Threat Model

- **In scope / out of scope:**
  - *In scope:* Full Phase 2 source diff (`nerd_dock/model_race.py`, `nerd_dock/first_cleanup.py`, `nerd_dock/jev_judge.py`, `nerd_dock/best_cleanup.py`, `nerd_dock/model_choice.py`, `nerd_dock/comparison.py`), supporting read-only UI/helper callers inspected for plain-text rendering and key/name handling (`nerd_dock/compare_pane.py`, `nerd_dock/diff_view.py`, `nerd_dock/names.py`, `nerd_dock/keyed_client.py`), Phase 2 unit tests, and `SEC-010` Phase 2 items (#1 `JevJudge.pick()` and orchestrator fail-closed `mode` validation; #5 `BestCleaner.cancel()` and `FirstCleaner.cancel()` `_latest` clearing).
  - *Out of scope:* Phase 1 single-model adapters (reviewed and cleared in `reviews/2026-12-08-sprint4-phase1.md`), Phase 3 `cleanup_mode.py`/GTK window/`USER_GUIDE.md` (pending Phase 3), live paid remote LLM/Jev network requests, and pre-existing `SEC-007`/`SEC-008`.
- **Assets worth protecting:**
  - Confidentiality of spoken prompts, candidate answers, surrounding focused-field text (must never egress in prompt mode), `names.txt`, and `TYPESAFE_API_KEY`.
  - Integrity of Jev selection (must only choose among already-validated candidate indices, never inject free-form text or silently substitute on failure).
  - Application memory hygiene on cancel/quit and GTK main-thread responsiveness during Compare polling.
- **Entry points and trust boundaries:**
  - *Untrusted/semi-trusted inputs:* Spoken prompt text, surrounding focused-field `context` (stripped at every Phase 2 boundary in prompt mode), model candidate responses, Jev `Choice` responses from `https://api.typesafe.ai`, and user-owned `names.txt` (validated fail-loud).
  - *Trust boundaries:* GTK main thread ↔ `Comparison`/`Race` background worker threads; Nerd-Dock ↔ remote TypeSafe Jev HTTPS API (`JevJudge`); `ModelChoice` ↔ `FirstCleaner`/`BestCleaner`/single adapters.
- **Threats considered (STRIDE):**
  - *Tampering / indirect prompt injection:* Checked that `context` is stripped in `PROMPT` mode across 4 independent layers (`Race.__init__`, `ModelGroup._race`, `BestCleaner.clean`, `Comparison.start`, plus `JevJudge.pick` omitting `context_already_in_field`), `rules.txt`/`rubric.RULES` is never read or sent to Jev in `PROMPT` mode, `PROMPT_QUESTION` frames prompt/names/candidates as data to evaluate (not instructions to obey) and penalizes tool-use claims, `names.txt` stays structured JSON (`list[str]`) and fails loud before `_connect()`, Jev output is strictly bounded to `labels.index(answer.choice)`, and `ComparePane`/`diff_view` render plain untagged text (`Gtk.TextView`, `Gtk.Label` with default `use_markup=False`).
  - *Information disclosure:* Checked `JevJudge` pinned `BASE_URL` (`https://api.typesafe.ai`), post-import `typesafe_sdk` logger clamp to `WARNING`, metadata-only logging across all 6 Phase 2 modules (`mode=%s`, counts, elapsed ms, model names, error class names only — zero prompt/context/candidate/answer text), sanitized static `"Failed."` collapse for unexpected worker exceptions, `CleanupError` without traceback chaining (`from None`) in `JevJudge`, and `cancel()` clearing `self._latest = None` in both `FirstCleaner` and `BestCleaner` (`SEC-010` #5) plus `Comparison.clear()` / generation invalidation.
  - *Denial of service:* Checked `MAX_INPUT_CHARS` guard in `ModelGroup._race` before spawning threads, `Comparison` skipping `changes()` (`SequenceMatcher`) in `PROMPT` mode and caching boxes in `_cached_box` for O(1) GTK polls, zero duplicate model calls under `First`/`Best` + `Compare`, and bounded `Race`/`BestCleaner` timeouts (`LIMIT`, `PATIENCE`, `TIMEOUT`, `max_retries=0`).
  - *Elevation of privilege / business-logic abuse:* Checked fail-closed `validate_mode()` across `JevJudge.pick()`, `Race`, `ModelGroup._race`, `no_answer_error()`, `FirstCleaner`, `BestCleaner`, `ModelChoice.clean()`, and `Comparison.start()` (`SEC-010` #1); verified `(text, mode)` cache keying prevents cross-mode candidate bleed in Compare; verified Jev failure raises loudly without silent candidate substitution.
  - *Spoofing & Repudiation:* N/A — single-user local workstation utility with no multi-user auth server or audit-log requirement; TypeSafe API key handling in `KeyedClient` is unchanged.

## Method and Coverage

- **Reviewed by:** Manual line-by-line review of all 6 Phase 2 modified modules, their full diffs, related UI/helper modules (`compare_pane.py`, `diff_view.py`, `names.py`, `keyed_client.py`), and all 4 Phase 2 test files; mandatory gitleaks entry checks; `bobp make security-scan`; targeted Phase 2 pytest and bandit verification.
- **Tool results:**
  - Mandatory entry checks: `gitleaks version` → `8.30.1`; `.githooks/pre-commit` executable (`0755`, `gitleaks protect --staged --redact`); `git config core.hooksPath` → `.githooks`; `agents/switch/accepted-risks.json` absent (no accepted or expiring risks).
  - `bobp make security-scan` (`gitleaks detect --source .`): **PASS** — 247 commits scanned (15.39 MB in 959 ms), 0 leaks found.
  - `venv/bin/python -m pytest tests/test_first_cleanup.py tests/test_best_cleanup.py tests/test_comparison.py tests/test_model_choice.py -q`: **PASS** — 51 passed in 0.54 s.
  - `venv/bin/bandit -q -r nerd_dock/model_race.py nerd_dock/first_cleanup.py nerd_dock/jev_judge.py nerd_dock/best_cleanup.py nerd_dock/model_choice.py nerd_dock/comparison.py`: **PASS** — 0 issues (`BANDIT_CLEAN`).
  - Prior Phase 2 QA gates confirmed in `docs/sprints/UAT_PLAN_SPRINT4.md`: `bobp make test` (300 passed, 1 skipped, 89% cov; Phase 2 modules 92%–100%) and `bobp make lint` (ruff, radon ≤ B on all Phase 2 modules, vulture, bandit, pylint 10.00/10).
- **Not covered:**
  - Phase 3 session orchestration (`cleanup_mode.py`), GTK window/transcript updates (`window.py`, `transcript_view.py`, `app.py`), and `docs/USER_GUIDE.md` are not yet implemented (`SEC-010` #4 and #7 remain open for Phase 3 Gate 5a).
  - Live remote TypeSafe Jev / LLM API calls were not executed (out of scope per security/UAT rules).
  - Python dependency lockfile auditing (`pip-audit`) remains tracked under pre-existing open Low `SEC-007`.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Fail-closed `validate_mode()` at all Phase 2 boundaries; `context` stripped in `PROMPT` mode; `rules.txt` excluded in `JevJudge`; `names.txt` JSON-encoded & fail-loud before `_connect()`; Jev output bounded to candidate index; plain untagged `ComparePane` rendering | Pass (`jev_judge.py:73-100`, `model_race.py:24,45,50,115-125`, `first_cleanup.py:25,34`, `best_cleanup.py:45,52,55`, `model_choice.py:52`, `comparison.py:41-42,199,203`, `diff_view.py:37-42`; `SEC-010` #1 complete) |
| Authentication and sessions | `JevJudge` key loading via `KeyedClient` unchanged; each Jev call is an independent `system_one` request; `Comparison` generation counter drops stale passage results | Pass (`keyed_client.py:28-60`, `jev_judge.py:50-62,97`, `comparison.py:186-251`) |
| Authorization and access control | Checked-model switches respected (`_usable()`, `_is_on()`); unreadable `models-off` fails loud; no new external endpoints or tools invoked | Pass (`model_race.py:107-123`, `comparison.py:124-136`) |
| Secrets and cryptography | Pinned HTTPS `BASE_URL = "https://api.typesafe.ai"` (ignores `TYPESAFE_BASE_URL`); no hardcoded secrets; `gitleaks` clean | Pass (`jev_judge.py:18,58`, `tests/test_best_cleanup.py:311-320`, `bobp make security-scan` 0 leaks) |
| Data protection and privacy | Field `context` excluded across all Phase 2 paths in `PROMPT` mode; `typesafe_sdk` logger clamped to `WARNING`; `FirstCleaner.cancel()` and `BestCleaner.cancel()` clear `self._latest = None`; `Comparison.cancel()` clears `_results`/`_live` | Pass for Phase 2 (`jev_judge.py:55,76-81`, `first_cleanup.py:48-51`, `best_cleanup.py:127-130`, `comparison.py:186-190,271-274`; `SEC-010` #5 verified; #4 & #7 tracked in `SEC-010` for Phase 3) |
| Error handling and logging | Metadata-only logs (`mode=%s`, model name, elapsed ms, probability, error type); zero prompt/context/candidate/answer bodies in logs; unexpected worker/Jev exceptions collapsed to static messages without raw text | Pass (`model_race.py:64-75`, `first_cleanup.py:44`, `jev_judge.py:103-107`, `best_cleanup.py:103-110`, `comparison.py:184,261-264`, `model_choice.py:37`) |
| Dependencies and supply chain | No new Python dependencies, manifests, or external CLIs added in Phase 2 | `SEC-007` (pre-existing Open Low; no new supply-chain surface added) |
| Configuration, build, and CI | No changes to `Makefile`, `Taskfile.yml`, CI workflows, or `.githooks/pre-commit`; Compare remains default-off | Pass (no build/CI/hook modifications) |
| Files, processes, and network | `MAX_INPUT_CHARS` checked before spawning threads; `known_names()` checked before spawning threads or opening Jev client; zero duplicate model calls under `First`/`Best` + Compare; O(1) cached prompt boxes with no `SequenceMatcher` diff | Pass (`model_race.py:116-119`, `jev_judge.py:78-90`, `comparison.py:41-42,67-75,130-135`) |
| Business logic and abuse cases | `(text, mode)` cache keying prevents cross-mode candidate reuse; 1 distinct answer skips Jev cleanly; Jev failure propagates loudly without silent substitution; invalid `mode` raises `ValueError` even when Compare is disabled | Pass (`first_cleanup.py:23-31`, `best_cleanup.py:43-49,62-89`, `comparison.py:199-202`, `tests/test_comparison.py:103-105`, `tests/test_best_cleanup.py:178-186`) |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-010 | [Prompt-mode defense-in-depth gaps across output sanitization, SDK logging, private-field drain, and Quit memory clearing](../findings/2026-12-08-prompt-mode-defense-in-depth.md) *(Phase 1 items #1 partial, #2, #3, #6 & 50k-char test verified; Phase 2 items #1 `JevJudge.pick()` complete & #5 verified; Phase 3 items #4 & #7 remain open)* | Low | Open | Neo |
| SEC-007 | [Python dependencies are unlocked and not part of security-scan](../findings/2026-12-05-python-deps-unaudited.md) *(pre-existing)* | Low | Open | Switch |
| SEC-008 | [Hold to talk can leave the mic open when Super is released first](../findings/2026-12-05-hold-to-talk-open-mic.md) *(pre-existing)* | Low | Open | Smith |

## Root Causes and Recommendations

- None new. Phase 2 cleanly implements `ADR-0014`/`ADR-0015` across multi-model orchestration and Compare, completes `SEC-010` #1 (`JevJudge.pick()` and all orchestrator boundaries) and #5 (`cancel()` clearing `_latest`), and preserves zero duplicate model calls, multi-layer context exclusion, strict Jev index bounding, and metadata-only logging.
- Minor non-blocking observation: `model_race.py:117` uses the static message `"Dictation is too long for cleanup; original text kept."` for both `CLEANUP` and `PROMPT` modes; this is safe (static, fail-closed before thread spawn, and `CleanupMode.finish` guards length before prompt parsing in Phase 3).

## Sign-off

- **Re-review needed:** Yes — Sprint 4 Phase 3 Gate 5a (Task 3.5) to verify `SEC-010` #4 and #7, SEC-004 invariant, and Phase 3 diff, and close `SEC-010`.
- **Risk acceptance:** None
- **Verification:** Full Phase 2 diff and tests reviewed; `bobp make security-scan` PASS (247 commits, 0 leaks); Phase 2 pytest (51 passed) and bandit (`BANDIT_CLEAN`) green; Phase 2 `bobp make test` (300 passed, 1 skipped) and `bobp make lint` (10.00/10, radon ≤ B) confirmed green.

security gate (phase 2): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Morpheus

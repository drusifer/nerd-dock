# Security Review: Sprint 4 Phase 3 — Session Orchestration, Window/Output UX & User Documentation (Gate 5a)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-08 / Switch
- **Target and version:** Uncommitted Sprint 4 Phase 3 diff over `4f139b5` (`main`) — `nerd_dock/cleanup_mode.py`, `nerd_dock/transcript_view.py`, `nerd_dock/window.py`, `nerd_dock/app.py`, `docs/USER_GUIDE.md`, and Phase 3 tests (`tests/test_cleanup_mode.py`, `tests/test_cleanup_window.py`, `tests/test_app_lifecycle.py`)
- **Assurance level:** L2 standard — wires end-to-end prompt command orchestration (`CleanupMode`), private-field/overflow/stream-error gating, SEC-004 preedit/manual-copy delivery, Quit memory clearing, plain-text GTK presentation, and user-facing security disclosures
- **Findings:** 0 new (Critical 0, High 0, Medium 0, Low 0, Info 0); 1 closed (`SEC-010` Low — items #4 and #7 verified, marking all #1–#7 **Fixed**; `SEC-009` Medium already **Fixed** in Phase 1); 2 pre-existing open Low (`SEC-007`, `SEC-008`)
- **Related work:** `reviews/2026-12-08-sprint4-design.md` (Gate 2b), `reviews/2026-12-08-sprint4-phase1.md` (Phase 1 Gate 5a, closed `SEC-009`), `reviews/2026-12-08-sprint4-phase2.md` (Phase 2 Gate 5a), `SEC-010` (Fixed), `SEC-004` (closed invariant verified intact), `docs/sprints/ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, `docs/sprints/UAT_PLAN_SPRINT4.md` (Phase 3 & Full Sprint 4 PASS)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Perform Phase 3 / final Sprint 4 code review (`*lead review phase-3`, Task 3.6) against `ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, and complexity hygiene | Immediate next step |
| Tank | Perform Stage 3 SDLC conformance check (`*devops sdlc-check`, Task C.1) including clean-copy rebuild and `bobp make security-scan` | After Phase 3 code review |
| Switch | Coordinate `SEC-007` Python dependency lockfile and `security-scan-python` target with Tank | Post-Sprint 4 hardening backlog |

## Scope and Threat Model

- **In scope / out of scope:**
  - *In scope:* Full Phase 3 source and documentation diff (`nerd_dock/cleanup_mode.py`, `nerd_dock/transcript_view.py`, `nerd_dock/window.py`, `nerd_dock/app.py`, `docs/USER_GUIDE.md`), Phase 3 tests (`tests/test_cleanup_mode.py`, `tests/test_cleanup_window.py`, `tests/test_app_lifecycle.py`), read-only verification of supporting callers/invariants (`nerd_dock/dictation.py`, `nerd_dock/transcript.py`, and confirming `nerd_dock/ibus_engine.py` is untouched), and closing `SEC-010` items #4 and #7.
  - *Out of scope:* Phase 1 single-model adapters and Phase 2 multi-model/Compare modules (already reviewed and cleared in `reviews/2026-12-08-sprint4-phase1.md` and `reviews/2026-12-08-sprint4-phase2.md`), live paid remote LLM/Jev calls, and pre-existing `SEC-007`/`SEC-008`.
- **Assets worth protecting:**
  - Confidentiality of password/private-field dictations, spoken prompts, LLM answers, and surrounding focused-field text.
  - Committed document integrity in focused desktop applications (`SEC-004`).
  - Memory hygiene on Quit (`_results`, `transcript`, `result`, `diff`, `mode`, `_pending`, `_latest`, plus cleaner/comparison `_latest`).
  - User awareness of terminal multi-line execution behavior and `agy` temporary namespace crash residue.
- **Entry points and trust boundaries:**
  - *Untrusted/semi-trusted inputs:* Live STT word streams (`Session.receive()`), completed spoken transcripts (parsed only after private/overflow/stream-error gates), model answers returned via `_results` queue, focused-field `context` (excluded in prompt mode), and GTK user interactions (`choose`, `Copy answer`, Quit).
  - *Trust boundaries:* STT/model worker threads ↔ GTK main thread (`CleanupMode.drain`/`sync`/`shutdown`); Nerd-Dock ↔ focused desktop applications via IBus preedit/commit (`SEC-004`); Nerd-Dock ↔ desktop notification daemon (`Gio.Notification`) and stdout/journald logs.
- **Threats considered (STRIDE):**
  - *Tampering / committed-text corruption (`SEC-004`):* Confirmed `nerd_dock/ibus_engine.py` is completely untouched (zero committed-text deletion paths). `_accept()` calls `replace_passage(session.token, session.text, replacement)` matching the raw preedit string and falls back to `invalidate_passage()` + manual copy on failure. `choose()` and `window._choose()` write only to `Transcript` and the clipboard — never to the focused field. `_keep_aside()` never modifies the focused field.
  - *Tampering / indirect prompt injection & UI markup injection:* Confirmed `_launch()` passes `context=""` and identical `session.input_text` and `mode=session.mode` to both `self._cleaner.clean()` and `self.comparison.start()`. Confirmed all GTK displays (`Adw.Banner(use_markup=False)`, plain `Gtk.Label`, plain `Gtk.TextView` in `TranscriptView`) render untagged text with zero Pango markup evaluation.
  - *Information disclosure:* Confirmed private-field (`_is_private(session)` checking both sticky `session.token.sensitive is True` and live `self._entry.private_field is True`), overflow (`session.overflow`), and stream-error (`failed`) short-circuit in `_skip_reason()` before `parse_command()` — keeping `session.mode = CLEANUP` in logs (never revealing whether `prompt` was spoken in a password field), blocking `drain()` from adding words to `self.transcript`, and calling `self.transcript.clear()` on `reason == "sensitive"` (`SEC-010` #4). Confirmed `shutdown()` drains `self._results`, clears `transcript`/`result`/`diff`/`_pending`/`_latest`/`_sessions`, resets `mode = CLEANUP`, and cancels cleaner & comparison (`SEC-010` #4 + #5). Confirmed metadata-only logs (`mode=%s`, counts, ms, static reasons) and zero prompt/response bodies in logs or `Gio.Notification` messages.
  - *Denial of service:* Confirmed `MAX_INPUT_CHARS` overflow check runs before `parse_command()`, prompt mode skips `changes()` (`self.diff = ()`), `TranscriptView.show_text` resets scroll to line 1 cleanly on replacement without appending infinitely, and `_drain_results()` prevents shutdown hangs.
  - *Elevation of privilege:* Confirmed no new D-Bus actions (`app.py` diff adds only `PROMPT` import and `prompt_mode` boolean argument), no auto-clipboard copying, and explicit terminal multi-line execution warning in `docs/USER_GUIDE.md` (`SEC-010` #7).
  - *Spoofing & Repudiation:* N/A — single-user local desktop application with no multi-user auth server or audit-log requirement.

## Method and Coverage

- **Reviewed by:** Manual line-by-line review of all 5 Phase 3 modified files (`cleanup_mode.py`, `transcript_view.py`, `window.py`, `app.py`, `docs/USER_GUIDE.md`), their git diffs, Phase 3 unit/GTK tests (`test_cleanup_mode.py`, `test_cleanup_window.py`, `test_app_lifecycle.py`), and read-only checks of `dictation.py`, `transcript.py`, and untouched `ibus_engine.py`; mandatory gitleaks entry checks; `bobp make security-scan`; targeted pytest and bandit scans.
- **Tool results:**
  - Mandatory entry checks: `gitleaks version` → `8.30.1`; `.githooks/pre-commit` executable (`0755`, `gitleaks protect --staged --redact`); `git config core.hooksPath` → `.githooks`; `agents/switch/accepted-risks.json` absent (no accepted or expiring risks).
  - `bobp make security-scan` (`gitleaks detect --source .`): **PASS** — 247 commits scanned (15.39 MB in 713 ms), 0 leaks found.
  - `venv/bin/python -m pytest tests/test_cleanup_mode.py tests/test_cleanup_window.py tests/test_app_lifecycle.py -q`: **PASS** — 66 passed in 2.38 s (including real-GTK window fit, line-1 scroll, Compare click/drag, private-field drain/clear, overflow/stream-error ordering, Quit `_results` drain, and metadata-only log assertions).
  - `venv/bin/bandit -q -r nerd_dock/cleanup_mode.py nerd_dock/transcript_view.py nerd_dock/window.py nerd_dock/app.py`: **PASS** — 0 issues (`BANDIT_CLEAN`).
  - Prior Phase 3 QA gates confirmed in `docs/sprints/UAT_PLAN_SPRINT4.md`: full `bobp make test` (325 passed, 1 skipped, 90% cov) and `bobp make lint` (10.00/10, `CleanupMode.finish` radon B(9), all Sprint 4 modules ≤ B).
- **Not covered:**
  - Live paid remote LLM/Jev API requests and live third-party desktop app typing probes (covered by offline/mocked tests and real-GTK tests; Smith Stage 3 usability check in Task C.3).
  - Python dependency lockfile auditing (`pip-audit`) remains tracked under pre-existing open Low `SEC-007`.

## Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Private/overflow/stream-error short-circuit before `parse_command()`; `context=""` in prompt mode; identical `session.input_text` & `mode` to cleaner & comparison; plain-text GTK widgets (`use_markup=False`) | Pass (`cleanup_mode.py:222-308`, `transcript_view.py:39-60`, `window.py:42,87,212-224`) |
| Authentication and sessions | Session identity (`session is self._latest`) enforced in `finish()`/`sync()`; `begin()` revokes older passages; bare `prompt` skips models/Comparison/`names.txt` | Pass (`cleanup_mode.py:159-176,257-298,341-354`) |
| Authorization and access control | No new D-Bus actions; `choose()` and `Copy answer` are explicit user actions touching only `Transcript` + clipboard; SEC-004 (`ibus_engine.py` untouched, zero committed-text deletion) | Pass (`app.py:63-90,156-166`, `cleanup_mode.py:355-369,399-407`, `window.py:218,250-268`, `git diff nerd_dock/ibus_engine.py` empty) |
| Secrets and cryptography | No secrets in code, logs, notifications, or history; `gitleaks` clean | Pass (`bobp make security-scan` 0 leaks; `cleanup_mode.py:323-326`) |
| Data protection and privacy | `SEC-010` #4: `_is_private()` checks sticky `token.sensitive` + live `private_field` in `drain()` and `_skip_reason()`, `transcript.clear()` on `reason == "sensitive"`, `shutdown()` drains `_results` and clears `mode`/`result`/`diff`/`transcript`; `SEC-010` #7: `USER_GUIDE.md` discloses terminal newline execution and `agy` crash residue | Pass (`cleanup_mode.py:178-196,234-255,462-489`, `docs/USER_GUIDE.md:189-193,214-217,391-398`; `SEC-010` closed **Fixed**) |
| Error handling and logging | All `cleanup_mode` passage logs include `mode=%s` metadata only; unexpected worker exceptions collapse to static `_COPY[session.mode]["unexpected"]`; `Gio.Notification` sends only static `warning`/`error` strings (never prompt/answer bodies) | Pass (`cleanup_mode.py:253,278-281,309-334,365-369,382-412,444-449`, `app.py:167-172,232`, `tests/test_cleanup_mode.py:526-539,676-693`) |
| Dependencies and supply chain | No new Python dependencies, OS packages, external CLIs, or build targets added in Phase 3 | `SEC-007` (pre-existing Open Low; no new supply-chain surface added) |
| Configuration, build, and CI | No changes to `Makefile`, `Taskfile.yml`, CI workflows, or `.githooks/pre-commit`; Cleanup and Compare remain default-off | Pass (no build/CI/hook modifications) |
| Files, processes, and network | `shutdown()` wired via `app.do_shutdown()` → `dictation.shutdown()` → `cleanup.shutdown()`, cancelling cleaner/comparison and invalidating active preview in `finally`; no disk writes of transcripts/prompts/answers | Pass (`app.py:196-233`, `dictation.py:116-126`, `cleanup_mode.py:470-489`) |
| Business logic and abuse cases | Prompt mode never emits `"No edits needed."` in `_accept()` or `_keep_aside()`; moved-on recovery is quiet (no field edit/sound/notification); queued prompt behind busy cleanup reflects `PROMPT` mode; `Transcript.replace()` is a no-op while empty | Pass (`cleanup_mode.py:293-296,391-443`, `transcript.py:13-16`, `tests/test_cleanup_mode.py:395-455,569-591`) |

## Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-009 | [Codex adapter leaves active tool features, inherited user config, and unbounded turn reads open](../findings/2026-12-08-codex-tool-and-transport-hardening.md) | Medium | Fixed *(Phase 1)* | Switch |
| SEC-010 | [Prompt-mode defense-in-depth gaps across output sanitization, SDK logging, private-field drain, and Quit memory clearing](../findings/2026-12-08-prompt-mode-defense-in-depth.md) | Low | Fixed *(Phases 1–3)* | Switch |
| SEC-007 | [Python dependencies are unlocked and not part of security-scan](../findings/2026-12-05-python-deps-unaudited.md) *(pre-existing)* | Low | Open | Switch |
| SEC-008 | [Hold to talk can leave the mic open when Super is released first](../findings/2026-12-05-hold-to-talk-open-mic.md) *(pre-existing)* | Low | Open | Smith |

## Root Causes and Recommendations

- None new. All Sprint 4 design-gate findings (`SEC-009` Medium and `SEC-010` Low items #1–#7 + 50k-char `_PROMPT_RE` test) are now verified and closed as **Fixed**.
- All `STORY-NDOCK-14` security invariants (tool-less isolation across all 4 adapters, 3-layer field-context exclusion, `rules.txt` exclusion, fail-loud `names.txt`, per-passage isolation with warm `agy` profile-switch reset, private/overflow/stream-error gating before `parse_command()`, `SEC-004` zero committed-text deletion, Quit memory clearing, metadata-only logging, and `USER_GUIDE.md` disclosures) hold end-to-end across Phases 1–3.

## Sign-off

- **Re-review needed:** No — all Sprint 4 phases (1–3) have passed Gate 5a and all Sprint 4 findings (`SEC-009`, `SEC-010`) are closed. Re-review only if code changes during Morpheus review or Stage 3 closeout.
- **Risk acceptance:** None
- **Verification:** Full Phase 3 diff, `docs/USER_GUIDE.md`, and tests reviewed; `bobp make security-scan` PASS (247 commits, 0 leaks); Phase 3 pytest (66 passed) and bandit (`BANDIT_CLEAN`) green; Phase 3 full `bobp make test` (325 passed, 1 skipped) and `bobp make lint` (10.00/10, radon ≤ B) confirmed green.

security gate (phase 3): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

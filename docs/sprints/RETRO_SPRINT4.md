# Sprint 4 Retrospective — Prompt Command (`REQ-PROMPT-1`)

Recorded 2026-12-08 by Mouse from all nine persona retro entries in `agents/CHAT.md`,
`docs/sprints/UAT_PLAN_SPRINT4.md`, `docs/LESSONS.md`, `docs/SDLC.md`, security reviews under
`agents/switch/reviews/`, and `task.md`.

**Snapshot:** Tier 1 (Major) · 3 coding phases + Stage 3 closeout · **0 failed gates** ·
`325 passed, 1 skipped` (up from `223 passed, 1 skipped`; **90% total coverage**, all 14
real-GTK tests green on unlocked display) · `make lint` `10.00/10` (all 206 Sprint 4 blocks
radon `<= B`, `CleanupMode.finish` refactored from C-13 to `B (9)`) · `SEC-009` (Medium) and
`SEC-010` (Low) **Fixed** · 0 leaks (`gitleaks`), 0 accepted risks · 3 new lessons recorded
in `docs/LESSONS.md` (all `LESSON` rubric PASS).

---

## What Went Well

- **Full Stage 1–3 governance prevented rework.** Unlike Sprint 3 (where planning gates were
  skipped and defects surfaced at closeout), Sprint 4 ran Gate 1 (`USER_STORIES_SPRINT4.md`),
  Gate 2 (`ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`), Gate 2b (Switch threat model), and
  Step 3a (`task.md` plan review) up front. All 3 coding phases cleared Trin UAT, Switch
  Gate 5a, and Morpheus code review on the first pass with **0 failed gates**.
- **Early UX & security catches were cheap to build in.**
  - Smith's Gate 1 & Gate 2 notes caught `"Copy answer"` recovery copy, hyphenated non-trigger
    grammar (`prompt-based`), `TranscriptView` line-1 scroll on full replacement, `_keep_aside`
    skipping `"No edits needed."` in prompt mode, and `USER_GUIDE.md` field-context clarity
    before Neo wrote production code.
  - Switch's Gate 2b threat model scheduled `SEC-009` (Codex tool-less hardening/turn bounds)
    and `SEC-010` (#1–#7 defense-in-depth) directly into Phases 1–3, closing both findings
    before Stage 3 closeout.
- **Strong architectural discipline and complexity reduction.** All 7 `clean()` implementations
  share an identical `mode: Mode = CLEANUP` signature with `validate_mode()`, zero duplicate
  model calls across `First`/`Best (Jev)`/`Compare models`, zero new runtime dependencies, and
  `CleanupMode.finish` dropped from radon C to `B (9)`.
- **High-signal offline & real-GTK verification.** Offline `codex app-server` `config/read`
  proved `SEC-009` overrides with zero network calls; real-GTK tests caught the GTK 4
  `TextView` `vadjustment` top-margin quirk (`14.0` vs `0.0`) during Phase 3 implementation;
  Smith's Stage 3 E2E probes confirmed all 15 UAT scenarios (`rubric UAT`: all Strong).
- **Clean-copy SDLC conformance and fast debt cleanup.** Tank's `PYTHONNOUSERSITE=1` clean-copy
  rebuild confirmed Routine §6 compliance, updated `docs/SDLC.md` §9, and resolved pre-existing
  `B34` (`extension/` marked planned/not yet built) immediately after Oracle's `SDLC` rubric
  flagged `TRUE=FAIL`.
- **Live phase markers and clean task board.** Mouse posted `phase 1`, `phase 2`, `phase 3`,
  and `phase close` markers at actual phase entry (correcting Sprint 3's missing markers) and
  archived Sprint 3's board to `docs/sprints/TASK_SPRINT3.md`.

---

## What Can Improve

- **Locked GNOME Wayland screen stalls 2 frame-clock GTK tests.** During Tank's clean-copy
  desktop run while `org.gnome.ScreenSaver.GetActive` was `true`, two frame-clock-dependent
  tests in `tests/test_cleanup_window.py` stalled (`test_real_cleanup_action_persists_and_is_independent`
  and `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`). Both passed
  on unlocked sessions (Trin and Smith) and under `gtk-enable-animations=False` / `pump(200)`,
  and the behavior is now documented in `docs/SDLC.md` §9 and `docs/LESSONS.md`, but the tests
  remain sensitive to screen lock.
- **Pre-existing doc drift surfaced during closeout.** Oracle caught `B34` (`extension/` in
  `docs/SDLC.md` §1) and three older `docs/USER_GUIDE.md` field-context sentences that lacked
  cleanup-only qualifiers. Catching `B34` paused Task C.2 briefly until Tank fixed §1.
- **Minor prompt-mode copy/documentation edges remained.** Smith identified two non-blocking
  polish items at Stage 3 closeout: `docs/USER_GUIDE.md` Sounds table line 116 still phrases
  `audio-volume-change` only as cleanup improvement, and `nerd_dock/compare_pane.py` copy and
  locked-model tooltips remain generic/cleanup-phrased in prompt mode.
- **Board header hygiene.** While all checkboxes in root `task.md` were kept synchronized at
  every gate, the top `* **Status**:` metadata line stayed at its planning value until retro.
- **One defensive guard line uncovered.** Trin noted `nerd_dock/model_race.py:117` (defensive
  `MAX_INPUT_CHARS` check) has no dedicated unit test yet.

---

## By Role

| Role | Sprint 4 Highlights | Friction / Follow-up |
|---|---|---|
| **Neo** | Strict TDD across 3 phases; 0 rework; `CleanupMode.finish` radon C → B(9); offline `codex config/read` proof; caught GTK 4 `vadjustment` top-margin quirk | Locked Wayland stalls 2 frame-clock GTK tests; cover `model_race.py:117` |
| **Trin** | Per-phase UAT (15/15 scenarios in `UAT_PLAN_SPRINT4.md`); `325 passed, 1 skipped`, 90% cov, 14 real-GTK tests green | No live provider calls in UAT; `model_race.py:117` uncovered; carry forward G6 `NAMES_FILE` & `main.py` wiring |
| **Morpheus** | `ARCH_SPRINT4.md` + `ADR-0014`/`0015`; uniform 7× `clean()` contract; zero duplicate calls; 206 blocks ≤ B; 0 review rework | Pre-existing Sprint 3 debt remains out of scope (`B1`, GTK-thread diff, `Dictation.sync` C(14), atomic `models-off`, broken `names.txt` symlink) |
| **Oracle** | Groomed `ARCH`, `DECISIONS` (ADR-0014/0015 Accepted), `PRD`, `USER_GUIDE`, `README`, and 3 `LESSONS` entries; `SDLC` rubric caught `B34` | Full `docs/PRD.md` refresh (`B35`); add prompt answer note to `USER_GUIDE.md` Sounds table |
| **Mouse** | 3 short coding phases (7 Neo tasks: 1×L1, 3×L2, 3×L3; 9 phase gates; 6 closeout tasks); live phase markers; 0 failed gates | Keep `task.md` top `Status` line updated alongside phase markers |
| **Cypher** | Tight Tier 1 scoping (`STORY-NDOCK-11..14`) with `@Switch` ACs and explicit non-triggers prevented scope creep | Triage Sprint 4 polish + open Sprint 3 backlog after owner live verification |
| **Smith** | Gate 1/2 HCI notes implemented before closeout; `rubric UAT` all Strong; 3/3 `LESSON` PASS; 0 UX blockers | 2 minor polish items (`USER_GUIDE.md` line 116, `compare_pane.py` prompt tooltips); live desktop/LLM UX awaits owner |
| **Switch** | Gate 2b threat model + 3× Gate 5a reviews closed `SEC-009` (Medium) & `SEC-010` (Low); `SEC-004` intact; `bandit`/`gitleaks` clean; 0 accepted risk | `SEC-007` (Python lockfile + `security-scan-python` with Tank); pre-existing `SEC-008` |
| **Tank** | Clean-copy `PYTHONNOUSERSITE=1` rebuild confirmed Routine §6 conformance; updated `SDLC.md` §9; resolved `B34` | Locked-screen GTK flake; `SEC-007` lockfile/target; `CLAUDE.md` direct pytest line; optional `PYTHONNOUSERSITE=1` in `setup` |

---

## Action Items

1. **Keep root `task.md` `Status` header synced on phase transitions** (*Owner: Mouse*): update
   the top `Status` line whenever posting `phase <N>` or `phase close` markers so board headers
   never lag behind checked tasks.
2. **Harden frame-clock-sensitive GTK tests for locked sessions** (*Owner: Neo / Trin, next
   eligible sprint*): make `test_real_cleanup_action_persists_and_is_independent` and
   `test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append` resilient when
   GNOME ScreenSaver is active (e.g., `gtk-enable-animations=False` or deterministic pumping).
3. **Owner live verification after release decision** (*Owner: Project Owner*): run `make run`
   or `make install` and test `prompt ...` end-to-end against live Codex, Claude, Gemini
   (`agy`), Inkling, and Jev providers in real desktop fields before considering live behavior
   closed.
4. **Preserve Stage 1–3 upfront gates for all Tier 1 work** (*Owner: All personas*): keep
   pairing upfront Gate 1/2/2b reviews with offline CLI `config/read` probes and per-phase
   UAT/Security/Lead gates — this directly eliminated Sprint 3's late-rework pattern.

---

## Candidate Backlog Items (for Cypher Triage)

### New from Sprint 4
1. **Prompt-mode note in `docs/USER_GUIDE.md` Sounds table (line 116)** (*Source: Smith / Oracle*):
   extend `"Cleanup improved the text"` to also note that inserting a prompt answer plays
   `audio-volume-change`.
2. **Prompt-mode tooltips in `nerd_dock/compare_pane.py`** (*Source: Smith*): tailor the copy
   and locked-model tooltips (`Copy <name>'s text`, `<name> is the chosen cleanup model`) when
   displaying prompt answers so wording matches prompt mode.
3. **Unit test for `nerd_dock/model_race.py:117` (`MAX_INPUT_CHARS` guard)** (*Source: Trin / Neo*):
   cover the defensive length check in `model_race.py` for completeness.
4. **Stabilize locked-screen frame-clock GTK tests** (*Source: Tank / Neo*): prevent GNOME
   ScreenSaver from stalling the two frame-clock tests in `tests/test_cleanup_window.py`.

### Carried-Forward / Planned Follow-ups
5. **`SEC-007` — Python dependency lockfile + `security-scan-python` target** (*Source: Tank / Switch*):
   lock Python dependencies and add a documented Make/Task vulnerability scan target (SDLC
   mechanism change).
6. **Optional `PYTHONNOUSERSITE=1` in `make setup`** (*Source: Tank / Sprint 3 `B31`*): decide
   with owner whether `setup` should enforce `PYTHONNOUSERSITE=1` as a mechanism change so host
   `~/.local` packages never mask missing venv deps.
7. **`CLAUDE.md` direct `venv/bin/python3 -m pytest` line (SDLC §10.4)** (*Source: Tank*):
   owner's file still shows direct pytest invocation instead of `bobp make test ARGS=...`;
   flag for owner update.
8. **Pre-existing Sprint 3 engineering/doc/security debt** (*Source: Morpheus / Trin / Oracle / Switch*):
   - `B1`: remove silent Codex fallback in `model_choice.py`
   - `B35`: full refresh of `docs/PRD.md`
   - `G6`: decouple unit tests from the owner's real `names.txt` + `main.py` wiring coverage
   - `SEC-008`: hold-to-talk open-mic security/UX review
   - Architecture hygiene: move diff computation off GTK thread, reduce `Dictation.sync` below
     radon C(14), atomic `models-off` writes, broken `names.txt` symlink handling

---

## Limits of the Evidence

- **No live LLM/Jev provider calls or installed desktop run were performed by agents.** Per
  `docs/SDLC.md` §6–7, agents did not run `make run`, `make install`, `git commit`, `git push`,
  or live paid/network LLM/Jev queries. Real-provider prompt quality, latency, tool-less
  runtime behavior against live services, and desktop IBus/Wayland insertion in real target
  apps remain **owner-verified** upon running `make run` / `make install`.
- All Sprint 4 verification rests on the automated test suite (`325 passed, 1 skipped`, 90%
  coverage, 14 real-GTK tests on unlocked desktop), isolated E2E UX probes with stubbed
  adapters, offline `codex 0.174.0` `config/read` and `claude`/`agy` CLI flag probes, clean-copy
  `PYTHONNOUSERSITE=1` rebuild, `make lint` (`10.00/10`), `bandit`, and `gitleaks`.

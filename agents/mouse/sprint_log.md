# Sprint log

## Sprint 5: Fix command (planned 2026-12-08)

Prior board archived to `docs/sprints/TASK_SPRINT4.md`. No Tank Phase 0.

Retro 2026-12-08 (`docs/sprints/RETRO_SPRINT5.md`): 3 phases, 8 build tasks (3 L2, 4 L3, 1 L4); replacement off. C.2, C.5, C.6 open.

| Phase | Owner | Scope | Stories |
|---|---|---|---|
| 1 | Neo → Trin → Switch → Morpheus | `fix` end to end, replacement off | NDOCK-16 |
| 2 | Neo → Trin → Switch → Morpheus | BackSpace replacer and 120 s hold behind the off switch | NDOCK-17 |
| 3 | Neo → Trin → Switch → Morpheus | Italic command words | NDOCK-18 |
| Owner gate | User, Switch | Risk acceptance, then the owner's try | NDOCK-15 |
| Close | Tank, Oracle, Smith, Mouse, Cypher | SDLC check, docs, UAT, retro, launch | NDOCK-15..18 |

## Sprint 4: Prompt command (`REQ-PROMPT-1`, completed 2026-12-08)

- Tier 1 (Major). Stage 0 SDLC verified; Smith Gate 1 APPROVED (`USER_STORIES_SPRINT4.md`, `STORY-NDOCK-11..14`); Smith Gate 2 APPROVED (`ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, all 3 non-blocking impl notes delivered); Switch Gate 2b CLEAR (`SEC-009` Medium, `SEC-010` Low — both **Fixed** and verified across Phases 1–3). No build-env change (no Tank Phase 0).
- Velocity & complexity tally: **3 coding phases, 0 failed gates** — 7 Neo impl tasks (1×L1, 3×L2, 3×L3), 9 per-phase gate tasks (6×L2, 3×L3), 1 Stage 0 check (1×L1), 4 of 6 Stage 3 closeout tasks complete (C.1–C.4; C.5 Cypher launch & C.6 Oracle chat-report pending). Prior board archived to `docs/sprints/TASK_SPRINT3.md`.
- Final verification metrics: **`325 passed, 1 skipped`** (up from `223 passed, 1 skipped`, **90% total coverage**, all 14 real-GTK tests green on unlocked display); `make lint` `10.00/10` (all 206 Sprint 4 blocks radon `<= B`, `CleanupMode.finish` refactored from C-13 to `B (9)`); `gitleaks` 0 leaks across 247 commits; `bandit` clean; 0 accepted risks; `SEC-009` & `SEC-010` **Fixed**.
- Closeout gates: Tank `*devops sdlc-check` CONFORMS (clean-copy `PYTHONNOUSERSITE=1` rebuild + resolved `B34` in `docs/SDLC.md` §1); Oracle `*ora groom` (`DECISION` & `SDLC` rubrics PASS, 3 new `LESSONS.md` entries); Smith `*user test` APPROVE (`rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=S`, 3/3 `LESSON` PASS, isolated E2E UX probes PASS); Mouse `*sprint retro` complete (`docs/sprints/RETRO_SPRINT4.md`). Real live testing with owner's LLM/Jev providers & desktop app awaits owner `make run` / `make install`.

| Phase | Owner | Scope | Stories / Findings | Outcome |
|---|---|---|---|---|
| 1 | Neo → Trin → Switch → Morpheus | `prompt_command.py`, mode-aware `cleanup.py` & `model_choice.py`, all 4 single-model adapters (Codex, Gemini/`agy`, Claude, Inkling) + `SEC-009` & `SEC-010` (#1, #2, #3, #6, 50k regex) | NDOCK-11, NDOCK-14; SEC-009, SEC-010 | PASS (0 rework; 284 tests; `SEC-009` Fixed) |
| 2 | Neo → Trin → Switch → Morpheus | Multi-model orchestrators (`model_race.py`, `first_cleanup.py`, `jev_judge.py`, `best_cleanup.py`) & `comparison.py` plain-text prompt output + `SEC-010` (#1, #5) | NDOCK-13, NDOCK-14; SEC-010 | PASS (0 rework; 300 tests) |
| 3 | Neo → Trin → Switch → Morpheus | `cleanup_mode.py` (`finish()` radon B(9), Smith Note #2, `SEC-010` #4), `transcript_view.py`/`window.py`/`app.py` (Smith Notes #1 & #3), `docs/USER_GUIDE.md` (Smith Note #3, `SEC-010` #7) | NDOCK-11..14; SEC-010 | PASS (0 rework; 325 tests, 90% cov; `SEC-010` Fixed) |
| Close | Tank, Oracle, Smith, Mouse, Cypher | `*devops sdlc-check`, `*ora groom`, `*user test`, `*sprint retro`, `*pm launch Sprint 4`, `*ora report SPRINT_4` | NDOCK-11..14; SDLC §10 | C.1–C.4 PASS; C.5–C.6 pending |

## Sprint 3: Cleanup choices (close-out reviews done 2026-12-05)

- Owner-driven and iterative. Stage 1 planning gates were not run; no stories, sized
  tasks or phase markers, so no velocity figure.
- Delivered: selectable cleanup models, Best (Jev), First, comparison boxes, shared
  rubric and names list, hold release fix, audio/mic feedback, fail-loud read errors.
- Close-out: Trin FAIL then PASS (202 pass, 1 skip; lint); Switch no blocking findings;
  Morpheus changes requested then approved; Tank conforms; Oracle groom; Smith
  APPROVE without a live test.
- Retro: `docs/sprints/RETRO_SPRINT3.md`. Backlog: `docs/sprints/BACKLOG_SPRINT3.md`.
- Pending when written: commit/push, Cypher launch, Oracle chat report.

## Sprint 2: Cleanup mode (source completed 2026-12-02)

- Delivered separate remembered Cleanup switch; live native inline preview;
  after-stop Gemini/agy grammar commit; original-text fallback and explicit copy.
- Measured hydrogen-low short sample4.01s; not an SLA. Actual final GTK/controller/
  model/failure/focus/navigation probes passed. Full source90tests plus13affected
  post-extraction, lint/noC+, secrets and source SDLC conformance passed.
- SEC-004 rejected cached-span deletion. Native composition ownership removed
  document deletion; final security/code/UX gates approved. No risk accepted.
- Prior Sprint 1 incomplete board preserved in pending snapshot. Current root
  task.md remains the single active execution record.
- Retrospective/backlog in task.md: preserve real toolkit probes; distinguish live
  visibility from commitment; explicit CLI permission/storage proof; phase markers
  should be posted at phase entry rather than reconstructed afterward.
- No install/restart/version bump/commit/push. These are separate owner actions.

## Sprint 1: Nerd-Dock the GNOME way (planned 2026-11-28)

| Phase | Owner | Scope | Stories |
|---|---|---|---|
| 0 | Tank | Build env: GTK 4, libadwaita, IBus typelib, extension tooling; drop ayatana, ydotool; install targets; SDLC | NDOCK-7 |
| 1 | Neo → Morpheus | Spike: IBus registration, switching, commit targets, GlobalShortcuts, Background portal | Open questions |
| 2 | Neo → Trin → Switch → Morpheus | IBus engine; delete `typing_tools.py` | NDOCK-1 |
| 3 | Neo → Trin → Switch → Morpheus | App + window + notifications; delete tray | NDOCK-2, NDOCK-6 |
| 4 | Neo → Trin → Switch → Morpheus | Shortcut + background status | NDOCK-4, NDOCK-5 |
| 5 | Neo → Trin → Switch → Morpheus | Shell extension | NDOCK-3 |
| Close | Tank, Oracle, Smith, Mouse, Cypher | SDLC check, docs, UAT, retro, launch | NDOCK-7 |

## Sprint 5 amendment (reopened 2026-12-09)

- Owner asked for `fix OLD to NEW` as a local find and replace (no model). Phase 4 added to `task.md` (3 build tasks, gates Trin, Switch, Morpheus), then Stage 3b re-close (Tank, Oracle, Smith, Mouse retro, Cypher launch, Oracle report).
- Model-based fix tasks 1.1, 1.3, 1.4, 1.5, 2.1 marked superseded, not deleted. Replacement stays off.

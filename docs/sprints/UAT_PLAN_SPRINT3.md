# UAT Plan: Sprint 3 cleanup choices, comparison boxes, names, rubric, hold release

- **Stories / criteria:** no Sprint 3 story document exists. Criteria below are the
  owner-requested behaviors as given in the close-out request.
- **Environment and build:** uncommitted tree on top of `eb8cfe6`; `typesafe-sdk` 0.7.6.
- **Date / tester:** 2026-12-05 / Trin (first run, then re-check after Neo's fixes).
- **Entry conditions:** fake models, mocked Jev and IBus, temporary files. No real model
  calls, no `make run` or `make install`.
- **Exit conditions:** every behavior has passing evidence; `bobp make test` and
  `bobp make lint` pass; no blocking defect.
- **Overall verdict:** **PASS** on the re-check. The first run was FAIL because of D1.

## Gates (re-check)

- `bobp make test`: 202 passed, 1 skipped (real-model probe), 20 warnings, 88% coverage.
- `bobp make lint`: PASS.
- First run, for reference: 187 passed, 1 skipped, 87% coverage, lint PASS.

## Scenarios

Each case ran as part of `bobp make test`, except where a probe is named. Probes used fake
models and temporary files, with an isolated `HOME`.

| ID | Behavior and expected outcome | Evidence | Actual | Verdict |
|---|---|---|---|---|
| UAT-1 | Best (Jev): Jev picks among distinct answers; Jev failure keeps the original; one distinct answer is not called a Jev pick; slow model left behind | `tests/test_best_cleanup.py` | As expected; a model that never answered now shows no time | PASS |
| UAT-2 | First: first successful answer wins, failures skipped, later answers fill boxes, no good answer keeps the original | `tests/test_first_cleanup.py` | As expected | PASS |
| UAT-3 | One box per model; saved checkbox; unchecked model not run; chosen model locked | `test_best_cleanup.py::TestComparisonBoxes`, `test_cleanup_window.py::test_picked_box_is_outlined_and_checkboxes_switch_models` | As expected; window-to-app switch chain untested (G1) | PASS |
| UAT-4 | Gold star and Jev scores on boxes; Jev time on the status line only | `test_best_scores_the_model_boxes_without_adding_one`, `test_the_time_jev_added_is_measured_on_its_own`, `test_the_status_names_the_pick` | As expected on the applied path; recovery path shows no Jev line (D6) | PASS with defect |
| UAT-5 | Comparing with Best or First stays responsive after the result arrives | Probe: `Comparison.results` after a finished passage, First and Best, 4 fake models, prose from the user guide; `test_a_box_is_diffed_again_only_when_its_answer_changes` | Later polls 0.01 to 0.02 ms median at 503 to 4133 chars. The first poll still computes the diffs once: about 7, 36, 111-137 and 425-433 ms | PASS (one-off cost noted) |
| UAT-6 | Sentence-by-sentence removed | Search of source, tests, docs; app test (first run) | No live reference remains | PASS |
| UAT-7 | `names.txt` goes with each request; edits apply at once; size bounded; a list that cannot be sent whole stops cleanup and says why | `tests/test_names.py`; probe of bad files and of Gemini, Codex, Claude, Inkling and Jev adapters with fake processes and clients | Unreadable, non-UTF-8 and oversize lists raise with the reason; no model call or request; locks released; no uncaught thread exception | PASS |
| UAT-8 | One ranked rubric for models and Jev, with spoken punctuation and examples | `tests/test_rubric.py`, review of `nerd_dock/rubric.py` | Same text reaches both. Model behavior under the rubric was not evaluated | PASS (wiring only) |
| UAT-9 | Hold to talk stops when Super comes up before Z; other keys ignored and passed through | `test_a_key_up_releases_when_super_was_let_go_first`, `test_only_super_or_z_coming_up_is_noticed` | As expected with mocks; live behavior is the owner's report, not observed here | PASS |
| UAT-10 | An unreadable `models-off` checks no model and is not overwritten; a failed save stays visible; both reach the status line and notify once | `tests/test_model_switches.py`, `test_a_settings_error_reaches_the_status_line_and_notifies_once`; probe with a single chosen model and compare on | As expected; no other model run or warmed. The chosen model stays locked on and runs | PASS |

## Fix verification

Each fix was reverted in a scratch copy and the suite rerun (baseline 202 pass, 1 skip).
All 14 reversions made at least one test fail.

| Defect | Status | Where | Reversions caught |
|---|---|---|---|
| D1 re-diff on every poll | Fixed | `nerd_dock/comparison.py:58-63,217-230` | cache removed; cache never refreshed |
| D2 made-up `0.0s` | Fixed | `nerd_dock/model_race.py:22` | default time restored to 0.0 |
| D3 silent names failures | Fixed | `nerd_dock/names.py:25-39`, `model_race.py:99` | unreadable, non-UTF-8, oversize, group precheck |
| D4 silent switch failures | Fixed | `nerd_dock/model_switches.py:30-56`, `app.py:140-152` | all on, overwrite, save error, warning, notification, wiring, group reason |

No fallback was added: only a missing file means "no names" or "nothing unchecked".

## Open items, none blocking

- **Residual D1:** the first diff of each box runs on the GTK thread
  (`nerd_dock/comparison.py:224`). The cost grows faster than the text. Accepted backlog.
- **D5 (low):** `cleanup_mode.py` with `model_choice.py` reads the verdict of the model
  selected when the result is applied. Accepted backlog.
- **D6 (low):** the recovery path never shows the verdict. Accepted backlog.
- **Backlog:** `nerd_dock/model_choice.py:17-20` silently uses Codex when the saved choice
  is unreadable; the `models-off` write is not atomic.
- **G6 (new, test hermeticity):** with an unreadable `names.txt` under `HOME`, 36 tests
  fail in 8 test files, because they read the real `~/.config/nerd-dock/names.txt`. A bad
  or unusual owner list can fail the gate. Trin to fix by patching `NAMES_FILE` in tests.
- **Observation:** the unreadable-switches message says "no model is checked"
  (`model_switches.py:8-11`), but a single chosen model stays checked, locked and in use.
- **Observation:** a names error resets the warm Gemini or Codex process
  (`cleanup.py:409`, `codex_server.py:145-147`), so the next cleanup starts cold.
- **Observation:** a dangling `names.txt` symlink counts as no file.
- **Nit:** `tests/test_ibus_engine.py:7` imports IBus without `gi.require_version`.

## Test gaps

- G1: checkbox to `window.py` to the `model-on` action to `Comparison` is not exercised
  end to end.
- G2: `main.py` has 0% coverage, including the `on_shortcut_key_up`, `groups` and
  `switches` wiring.
- G3: `JevJudge._create` is never run. Constructor, `system_one` and `Choice` arguments
  bind against the installed SDK offline (first run); no real request was made.
- G4: idle poll cost, a left-behind model's time and bad names or switch files are now
  covered. A model change while cleanup is pending is not.
- G5: no test for a Z press (for example auto-repeat) arriving after `key_up` while the
  passage is pending. Not verified live.
- G6: see above.

## Results and Handoff

- **Passed / failed / blocked:** 10 passed (UAT-4 with defect D6), 0 failed, 0 blocked.
- **Not done:** no live app run, no real model or Jev calls, no on-screen check.
- **Process gaps:** no Sprint 3 stories (`@Cypher`); key release comparison changes what
  SEC-001 promised and Jev adds a new recipient of dictation (`@Switch *sec review`).
- **Handoff evidence:** `agents/trin/UAT_SPRINT3_REPORT.md`.

# UAT Plan: Sprint 2 cleanup mode

- **Stories:** STORY-NDOCK-8..10 in `USER_STORIES_SPRINT2.md`.
- **Build:** current uncommitted source tree; installed user app is not replaced.
- **Date / tester:** 2026-12-02 / Trin; Smith runs final live usability checks.
- **Entry:** approved story/architecture/design/plan gates; fixtures use synthetic
  text and isolated configuration. Full stable-tree quality gates precede final pass.
- **Exit:** all required ACs have observed evidence, no blocking findings, explicit
  supported-context/CLI/model limitations; missing checks remain pending.

**SEC-004 revision:** the committed-span deletion experiment is withdrawn. Current
acceptance verifies visible native preedit with corrected/original exactly-once
commit, no document deletion. Earlier protocol/cached-span successes are historical
investigation evidence, not passing evidence for the revised implementation.

## Coverage map

| AC | Scenario |
|---|---|
| 8.1, 8.2, 8.4, 8.5 | UAT-1 |
| 8.3, 9.4 | UAT-2 |
| 9.1, 9.3 | UAT-3 |
| 9.2, 10.3 | UAT-4 |
| 9.5, 10.4 | UAT-5 |
| 9.6 | UAT-6 |
| 10.1, 10.5, 10.6 | UAT-7 |
| 10.2, 10.3 | UAT-8 |

## Scenarios

### UAT-1: Independent remembered Cleanup switch

- **Criteria:** 8.1/2/4/5.
- **Data:** fresh temporary preference path, fake available/unavailable CLI,
  toggle/hold preference fixtures; never use the owner's settings path.
- **Steps:** Run `bobp make test ARGS="tests/test_cleanup_mode.py
  tests/test_cleanup_window.py tests/test_actions.py tests/test_talk_mode.py"`.
  Inspect the default-off, persistence/session-snapshot, missing CLI and save-error
  cases; restart the isolated controller and observe the saved value.
- **Expected:** cleanup off on fresh config; mode survives restart independently;
  missing executable refuses enable; failure is sanitized; changing the switch
  does not change an active session's snapshot.
- **Actual:** final real-model enabled source suite passed 90 tests, including
  default-off, saved independent preference/session snapshots, missing-CLI
  refusal and actual GTK application action persistence. The last controller
  helper extraction passed 13 affected tests; actual action state follows errors.
- **Verdict:** PASS.
- **Evidence:** `tests/test_cleanup_mode.py`, `tests/test_cleanup_window.py`;
  final command: `toolbox run --container fedora-toolbox-45 env
  NERD_DOCK_LIVE_AGY=1 bobp make test` (90 pass, 3 deprecation warnings, 86% coverage).

### UAT-2: Actual window explains live words and processing

- **Criteria:** 8.3, 9.4.
- **Steps:** Launch the source window in an isolated synthetic app context with
  temporary settings; inspect independent **Cleanup** and **Hold to talk** controls.
  Enable cleanup, feed synthetic words, stop capture and hold fake cleanup pending.
  Observe mic state, status text and recovery controls without altering the user's
  real shortcut or live microphone. Record the actual command used by the probe.
- **Expected:** words described as a live inline preview committed after cleanup;
  **Cleaning
  text…** is distinct from listening; mic remains off during processing; Gemini
  destination is discoverable; no CLI implementation jargon in the toggle itself.
- **Actual:** actual GTK widgets/actions tests passed: separate controls, persisted
  cleanup action independent of hold, processing label, missing-CLI refusal and
  recovery visibility. Source text explicitly explains live inline preview and
  Gemini destination; ordinary cleanup-off entry remains immediate.
- **Verdict:** PASS (source window; no installed-app replacement).
- **Evidence:** `tests/test_cleanup_window.py` in the 90-test full run; real
  GTK field/controller probe described in `agents/neo/input_rewrite_spike.md`.

### UAT-3: Final words included once, empty transcript skipped

- **Criteria:** 9.1/3.
- **Steps:** Run `bobp make test ARGS="tests/test_cleanup_mode.py
  tests/test_dictation.py tests/test_stt_stream.py"`. In the fixture, emit words
  before and during the stop flush, drain queued words and stop the stream. Repeat
  with empty and failed streams and with each mic-control route.
- **Expected:** raw words preview live, final words enter the cleanup transcript
  before one model request, empty/failed streams make no cleanup request and there
  is no duplicate insertion. Stopping mic does not block on the model.
- **Actual:** final-word/flush, live preview ordering and empty/failed-stream
  tests passed. The receiver is joined before STOPPED and only an echoed marker
  confirms the final transcript; receiver exit alone cannot authorize cleanup.
  Real GTK first-word/whole-phrase preview was observed before the model commit.
- **Verdict:** PASS.
- **Evidence:** final 90-test run; tests/test_dictation.py,
  tests/test_stt_stream.py, tests/test_cleanup_mode.py and native GTK receipt.

### UAT-4: Finalize only the owned native live preview

- **Criteria:** 9.2, 10.3.
- **Data:** synthetic field containing `prefix ` and ` suffix`; dictated text
  includes Unicode. Use a dedicated InputContext, then an actual GTK text field.
- **Steps:** Execute `bobp make test ARGS="tests/test_ibus_engine.py"`. Run the
  input agent's actual GTK native-preedit probe with the private IBus daemon.
  Observe preview before stop, then corrected commit preserving existing prefix/
  suffix. Repeat focus loss/return, reset, user interaction, new session, failed
  cleanup, unsupported preedit capability and private/password purpose.
- **Expected:** live preview belongs to the input method; corrected or original
  text commits once. No committed application text is deleted. Focus/native reset
  finalizes the original once; late corrected results never commit into another
  field. Unsupported contexts remain ordinary raw text with explicit recovery.
- **Actual:** 14 native-preedit cases pass. Actual Gtk.Text preedit-changed
  observed first word and complete raw phrase while committed document stayed
  `Before  after`. Real AgyCleaner + CleanupMode produced
  `Before Hello, world.  after` in the final observed 4.01s run. Actual native
  move-cursor reset and focus-out each committed original once and refused late
  cleanup; other field remained untouched. The earlier cached-span experiment
  exposed SEC-004 and was removed, not retained as acceptance evidence.
- **Verdict:** PASS.
- **Evidence:** `agents/neo/input_rewrite_spike.md`; preserve distinction between
  protocol evidence and named-application compatibility.

### UAT-5: New sessions and quit finalize/invalidate old preview ownership

- **Criteria:** 9.5, 10.4.
- **Steps:** Run the stale/new-session, busy-worker/latest-pending and quit/late
  result tests in `tests/test_cleanup_mode.py`. Delay session A's result, dictate
  session B, complete responses in both orders; quit while a result is pending.
- **Expected:** old preview finalizes as original once; no interleaved transcript,
  overwritten new words, duplicate or late insertion; one active cleanup plus only
  the latest pending request; no persisted
  Nerd-Dock transcript; in-memory recovery clears on quit.
- **Actual:** new-session/late-result, latest-pending and quit tests pass;
  original invalidation/finalization is called before ending ownership. Real GTK
  focus/native reset refused a late result and preserved original exactly once.
- **Verdict:** PASS.
- **Evidence:** final 90-test run plus 13 affected helper tests and native GTK receipt.

### UAT-6: Real Gemini quality and speed

- **Criteria:** 9.6; measured-model selection.
- **Steps:** Use the backend's documented real `AgyCleaner` synthetic probe,
  including punctuation/grammar, names/numbers, Unicode and text phrased as tool
  instructions. Use only the adapter's deny/isolation policy. Record model and
  wall/model duration, outputs and whether any tool effects occurred. Do not
  attach a user transcript or expose credentials.
- **Expected:** proper grammar without added facts or executed instructions.
  Select the lowest observed latency among acceptable tested Gemini choices;
  target under 5 seconds on the short sample, report actual tail limitations.
- **Actual:** one short sample each: hydrogen-low 4.01s wall, carbon-low 5.35s,
  neon-low 5.55s; selected hydrogen preserved Alice/numbers and corrected grammar.
  Production adapter real-model test passed. A hostile synthetic tool request was
  denied and created no sentinel. Final real GTK/controller/model run took4.01s;
  additional runs3.51/5.51s show the under5s target is not a latency guarantee.
- **Verdict:** PASS with measured-sample scope; no broad speed/SLA claim.
- **Evidence:** `agents/neo/agy_spike.md`; exact invocation and caveats required.

### UAT-7: Failures, limits, logging and CLI records

- **Criteria:** 10.1/5/6.
- **Steps:** Run `bobp make test ARGS="tests/test_cleanup.py
  tests/test_cleanup_mode.py"`. Exercise timeout/descendant kill, oversized input,
  bounded stdout/stderr, malformed/nonzero/empty response, denied tool attempt,
  sensitive field and original-text retention. Inspect logs/notifications. Run
  real synthetic CLI probe and inspect only its own conversation IDs; verify
  targeted normal/error cleanup does not clear unrelated history.
- **Expected:** original preview finalizes once on cleanup failure; no partial
  commit, unbounded process/output/jobs, raw diagnostic
  leak or transcript/credential in logs/notifications. Nerd-Dock writes no history;
  temporary CLI records, completed-request cleanup and failed-request/crash residue are accurately
  documented. Remote service retention is not claimed controlled.
- **Actual:** bounded input/output/CLI capture, process-group timeout including
  child process, invalid/error/empty/model-tool reply, private-field and recovery
  tests passed. Actual own CLI UUID cleanup works; failed/crashed requests may
  retain CLI records as documented. Raw diagnostics are discarded and reviewed
  notifications contain only fixed status/error text. Real GTK + controller with
  injected cleaner failure finalized raw text once, without deleting the document.
- **Verdict:** PASS with disclosed CLI/service retention limitations.
- **Evidence:** backend report, native GTK final receipt, final source security
  report and full90/affected13 test output; security-scan108commits/no leaks.

### UAT-8: Explicit recovery and clipboard control

- **Criteria:** 10.2/3.
- **Steps:** Use synthetic invalidated-preview fixture and actual source window.
  Open readonly original/cleaned recovery views after focus/edit invalidation.
  Verify clipboard is untouched until **Copy cleaned** is clicked, then assert
  only the cleaned result is copied. Do not use the owner's clipboard in tests.
- **Expected:** original remains in the target; no duplicate raw insertion or
  automatic clipboard mutation; recovery needs no extra model request.
- **Actual:** invalidated-preview controller test exposes original/cleaned text
  without another model call. Actual GTK readonly recovery view/button test passed;
  a mocked clipboard boundary was untouched until the actual button's clicked
  signal, then received exactly the cleaned result. No user clipboard was altered.
- **Verdict:** PASS (real widget handler with isolated clipboard boundary).
- **Evidence:** final tests/test_cleanup_window.py and cleanup-mode cases.

## Results and handoff

- **Executed final scenarios:** 8 passed / 0 failed / 0 pending for source scope.
- **Overall verdict:** PASS — final current-design source tests, real CLI and
  actual GTK native-preview/controller model/failure/focus probes reconciled.
- **Open impact:** cleanup-on uses native preedit; automatic final delivery is
  supported only while preview ownership is valid. Original text finalization is
  fallback; there is no destructive cached-span replacement path.
- **Handoff:** root owns final source verification and records actual commands;
  Trin reconciles evidence before Switch/Morpheus/Smith final acceptance.

## Reproducible receipts and limitations

The final full command was `toolbox run --container fedora-toolbox-45 env
NERD_DOCK_LIVE_AGY=1 bobp make test`: **90 passed, 3 existing PyGI deprecation
warnings, 9.49s, 86% coverage**, real window module100%. A behavior-preserving
CleanupMode result-helper extraction then passed `bobp make test ARGS='-q -k
cleanup_mode'`: **13 passed, 77 deselected**. Latest `bobp make lint` passed
with no C-or-worse functions; `bobp make security-scan` passed108commits/no leaks.
The same venv had been removed/rebuilt successfully before the native-preview
correction; no mechanism/dependency changed, so it was not rebuilt again.

The actual client probe used an isolated host IBus daemon and temporary GTK field:
`flatpak-spawn --host env PYTHONPATH=/var/home/drusifer/Projects/nerd-dock python3
/tmp/nerd_dock_gtk_probe.py`. Its full observed outputs, isolation and disposal are
recorded in `agents/neo/input_rewrite_spike.md`. No probe process remains running.
The injected failure tested the real controller/GTK target while substituting only
the cleaner failure, rather than deliberately breaking the owner's provider auth.

Application-controlled programmatic cursor placement can relocate a native IME
composition without resetting it. Native user navigation/focus were verified;
arbitrary programmatic moves are not promised to cancel cleanup. There is no
document-deletion path. Terminals/Electron and the user's physical mic/shortcut
journey were not exhaustively retested; this is source acceptance with actual GTK
evidence, not an installed-app release or universal compatibility claim.

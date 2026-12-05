# Neo state

## Context
- 2026-12-02 cleanup backend subtask: `cleanup.py` + `tests/test_cleanup.py` ready;
  AgyCleaner.available / clean(str)->str, sanitized CleanupError; measured
  hydrogen-low fastest of three short probes. Receipt: agents/neo/agy_spike.md.
  16 targeted tests passed including real CLI, group timeout and exact UUID cleanup.
  CLI record cleanup is best effort; abrupt exits can retain CLI history.
- 2026-12-02: hold-to-talk shipped (ADR-0006): `talk_mode.py`, `portal_shortcut.py`, `hold-to-talk` action, window switch, autostart while in hold mode.
- The portal delivers Activated/Deactivated for Super+Z only while the custom keybinding is cleared; key repeat re-sends Activated.

## Current Task
2026-12-05 CLOSE-OUT BLOCKERS FIXED (100%), uncommitted, not installed:
Trin D1/M1 box cache (comparison.py `_cached_box`), D3/D4/M2 fail loud
(names.py, model_switches.py, new cleanup_error.py, settings_error -> status line
+ notification), D2 no made-up time (Candidate.seconds None), SEC-005 pinned.
202 pass/1 skip, lint PASS. Next: Trin re-runs UAT-5 + gates, Morpheus re-checks
M1/M2, Switch SEC-005; Oracle documents the new error behavior. Left in backlog:
model_choice.py silently falls back to Codex if unreadable; models-off write is
not atomic; first diff of each box still runs on the GTK thread.

2026-12-04 23:35 COMPARE GRID built (`compare_pane.py`): two columns beside the
controls, window 420x640 -> 1180x780 while Compare is on. A wrapping panel title
triggers a GTK min>natural warning; keep titles ellipsized. 164 pass/1 skip,
lint OK, checked by offscreen screenshot. Not committed/installed.

2026-12-04 later SENTENCE BY SENTENCE switch built (`sentence_cleanup.py`,
config `sentence-mode`, default off; field still replaced once). 164 pass/1 skip,
lint OK. Live Inkling probe, simulated speech: wait after stop 4.4/3.3/6.1s whole
vs 2.2/1.6/3.4s split. CLI models untested in this mode. Not committed/installed.

2026-12-04 22:45 INKLING CLEANUP ADDED (`tinker_cleanup.py`, openai client,
Inkling-2-Small, reasoning_effort 0.1; key ~/.config/nerd-dock/tinker.env).
157 pass/1 skip, lint OK, live synthetic probe 1.9-2.8s. Not committed or
installed. Probes: 0.9 ~22s median; reasoning dominates latency, so output
streaming does not help. Open: owner `make run` and tries it; decide on
sentence-by-sentence cleanup; Switch review of Tinker data terms.

2026-12-03 14:05 Compare models (opt-in side by side: Claude sonnet + Codex CLI,
tools off) and field text as cleanup context (IBus surrounding text) built;
140 tests+lint pass; synthetic live probe of all three OK. Uncommitted, not
installed. Next: owner make run, tries real apps, then commit if asked.

2026-12-03 later: owner goal = know status by ear. network-connectivity-established=ready, -lost=mic
off, audio-volume-change=cleanup changed text (silent if unchanged), window-attention=failure (incl. release before ready).
Uncommitted, not installed. Next: owner `make run` and listens.

2026-12-03 SYSTEM CLICK SOUND DONE (supersedes the Kenney/deferred notes below):
sounds.py plays GNOME alerts/click.ogg (host path or /run/host) via paplay only;
bundled assets, package-data and aplay fallback removed. Tests+lint pass. Not
installed/restarted, uncommitted. Next: owner runs `make run` and listens.

2026-12-03 v0.4.0 SOURCE RELEASE HANDOFF: owner says current cleanup works really
well and explicitly asks to commit/cut release. Version0.4.0 in pyproject + module,
notes docs/releases/0.4.0.md. Preserve accepted bundled sound implementation;
desktop-native replacement was paused by owner while dictating and is NOT done.
Do not change/restart/install app, manipulate microphone or run live probes.
Release headless test initially exposed Gtk.init_check()==True with GDK display
None. Added real display guard to2GUI test classes (runtime code unchanged).
Headless release119pass+3asset subtests,8skip(7GUI+1live model); earlier full desktop
126pass+3subtests,1live skip. Lint passed; secret/history and staged hook scans
are release gates. Git HEAD initially908ce0f, origin/main same; no existing tags.
No gh binary/config/API token available, so release is annotated source tag
v0.4.0 per source-only SDLC, pushed with main via SSH; no binary/GitHub API release
or runtime deployment promised. This checkpoint precedes commit/publication: next
action is commit all reviewed sprint/follow-up files, tag, atomic push, verify
remote tag and clean tree. On resume inspect git/remote before repeating actions.

2026-12-02 21:06 owner follow-up DELIVERED: professional-polish prompt and downloaded
audio. User explicitly rejected generated sounds; removed click_wav/random noise,
rhythm synthesis, temp files and old waveform tests. Downloaded Kenney Interface
Sounds1.0 from creator OGA mirror (official Kenney cached download redirected403;
actual mirror https://opengameart.org/sites/default/files/kenney_interfaceSounds.zip).
CC0 license/credits bundled. Original click001/002/003 OGG decoded via existing
libsndfile to PCM16 WAV; no filtering/resampling/gain effects, no runtime dependency.
Each event plays one existing asset once: READY001(100ms), CLOSED002(10ms), CLEANUP003(10ms).
Setuptools package data includes WAV/license/credits; generated audio code is gone.
Prompt now requests professional clarity/flow/wording, filler/repetition/false-start
removal, useful paragraphs/lists; preserves meaning/details/names/numbers/technical
terms/uncertainty/language and text-only safety. No live model probe this turn.
25 adapter tests pass(1live skip); final126tests+3asset subtests pass,1live skip,
88%coverage; lint passed. Reduction127->126 is replacing2synthesis tests with1asset
test. Installed via bobp make run at21:05:33; fresh ownerPID184108, installed
cleanup.py/sounds.py/all3WAVs/license/credits hashes match source. User had changed
Hold OFF and Cleanup OFF, mic left on in toggle mode. Graceful stop requested to
flush, then refresh performed; saved preferences preserved. Current actual run
has phase=skipped while Cleanup OFF; user informed to enable toggle to try polish.
Downloaded assets themselves need user's listening verdict; no subjective quality
claim and no extra live STT/model connections were opened for testing. Original
earlier T3 Code native-preview failure remains unconfirmed if it recurs enabled.

2026-12-02 owner follow-up IN PROGRESS: quiet clicks were barely audible and no
visible cleanup correction in T3 Code's message box. Owner explicitly requires
only one server connection at a time; no new real STT/Gemini probes were opened.
Implemented louder 4–6ms non-tonal clicks (PCM parameters6000–8000, unity playback,
system volume unchanged). Reproduced old rapid-toggle overlap, now queue restart
until prior stream is STOPPED; hold release or another toggle cancels queued start.
Cleanup shows applied/unchanged status, distinguishes speech-finalization skips,
and notifies failures/recovery even with window hidden. Text-free metadata logs
phase/counts/model-duration and static native invalidation reason, never key/text.
127tests+3waveform subtests pass,1opt-in live-model skipped,88%coverage; lint passed.
Installed through bobp make run at20:52; owner restarted updated source at20:54:15,
verified current D-Bus ownerPID178520. Installed pipx modules also include fixes.
User asked how to know updated; answered confirmed running version then instructed
one dictation, stay in same field without typing5sec, open Nerd-Dock for outcome.
Root cause of reported no-correction in T3 Code remains UNCONFIRMED. Read-only ACP
review found no backend defect. Suspects: failed final STT marker (skip), Electron
reset/focus/typing/native context change (recovery), or unchanged model text. Do
not claim fixed based on diagnostics alone. Await one controlled user test/status;
current user-launched make run writes logs to their terminal, not necessarily
journald/build.out. No subprocess agents running or additional connections opened.

Earlier completed follow-ups (historical):
Latest follow-up COMPLETE: minimal noise clicks (not tones/beeps) at actual WS
open/close and successful cleanup apply; one/two/three-click rhythms. Audio WAVs
have very low PCM peaks; playback uses normal65536 stream volume to avoid double
attenuation, preserving system volume (Jabra sink unmuted51% during diagnosis).
One actual quiet paplay probe passed. Sound worker/queue bounded, spawn outside
GTK-facing lock, close kills/reaps and removes temp audio files.

Cleanup now uses persistent agy ACP, prepare-on-enable/saved-on, one fresh session
per passage; return before session-close/next-session prep. Keeps same model.
Actual production probes samePID: cold2.542s,warm1.744s,freshUUIDs; observed255MiB.
32-session recycle; private0700 ~/.gemini namespace holds temporary CLI records
until recycle/Quit; crash/interruption may retain it, no other history touched.
Cancel handles idle/busy/spawnrace, group and namespace removed in probe.

Verification:121 full tests passed,1opt-in real-model skipped,3waveform subtests;
separate real production two-call probe passed; lint(noC+) and112commit secrets
scan passed. Aggregate GTK row activation fixture was intermittent; Oracle/lead
consult backed a bounded isolated-process probe retaining all assertions. Exact
prior global-state contaminator not claimed. Final full suite passed.

Installed/refreshed via bobp make run; saved Hold/Cleanup ON, micOFF. Actual warm
agy child165655 and app165648 exited onQuit/run exit0; reopened installed app.
No version bump/commit/push. Receipts: agy_warm_spike.md and independent warm
ACP/click review under agents/switch/reviews/2026-12-02-warm-acp-clicks.md.

Sprint 2 cleanup implementation complete in source. User `/sprint till done`
with subagents authorized. Default-off independent Cleanup switch persists;
cleanup-on words are live native inline preview, finalized once as corrected text
after stop, or raw on error/interaction. Cached-delete design rejected under
SEC-004 after actual GTK cursor freshness failure; all document-deletion code
was removed. Current IBus uses only owned preedit + native commit.

Final revised full suite:90passed including real Gemini,86% coverage; last
behavior-preserving helper extraction checked by13 controller tests and lint
(no C+ functions). Secret scan:108commits,no leaks. Earlier environment was
rebuilt fresh through setup; bobp distclean hit its known deleted-log wrapper
error after successful removal. Only existing GLib signal deprecation warnings.

Actual private-daemon Gtk.Entry + production CleanupMode/AgyCleaner proof:
live inline first/full phrase, corrected commit4.01s, model failure raw once,
native cursor navigation raw once/no late result, focusout old field raw once
and new field untouched. Receipt: agents/neo/input_rewrite_spike.md. Disposable
probe scripts removed; no probe processes remain. Programmatic cursor placement
may relocate a toolkit's own composition; no application text is deleted.

Sprint source closeout is archived. Follow-up owner report: Cleanup absent after
make run, plus request for reliable Quit. Fixed stale GApplication owner by adding
restart.py, sequencing run stop -> install -> launch, and sharing APP_ID. Quit
now destroys window/releases sources and independently tears down dictation and
shortcut. Dictation closes mic/input even if cleanup fails; CleanupMode cancels
the cleaner; AgyCleaner kills active inference/record-cleanup groups without
blocking GTK and rejects future work after cancellation.

Follow-up validation:104 full tests including live Gemini,87%coverage; lint(noC+)
and security110commits/no leaks pass. New helper5, real Gtk Quit3, cancellation
and cleanup-error regressions were red before their fixes. Actual bobp make run
replaced ownerPID147050 with147364, cleanup action present; Quit exited run0,
released busname and both processes gone. Reopened updated installed app with
mic off, saved Hold on and Cleanup off. No version bump, commit or push.

## Next Steps
Release: inspect v0.4.0 and origin/main before repeating publication; final commit
and annotated tag are published after this checkpoint. Keep runtime untouched.
Owner has confirmed cleanup success; no further cleanup diagnosis is pending.
Desktop-native sounds remain deferred until the owner resumes that work.

Latest: report downloaded clicks and polish installed; Cleanup currentlyOFF by
user preference. Enable from UX to exercise polishing; current off-state skips
are expected. Preserve single-connection constraint and do not open live probes.
Await owner's listening and enabled-cleanup result in T3 Code; diagnose safe phase
metadata only if corrections still fail while enabled. No commit/push/version bump.

Immediate follow-up: user tests one dictation in T3 Code message box, leaving it
untouched5sec after release, then reports status below Cleanup switch/notification.
Use safe phase logs from that run (no transcript) to distinguish skip/model/recovery
before further changes. Only ONE live connection; do not launch another STT probe
while owner app exists. Current patched code serializes STT stop/restart. No server
probes needed for remaining diagnosis. Root cause/user-context acceptance pending.

Prior handoff notes:
Immediate: report clicks and warm cleanup installed; user's next real dictation
should cue open/closed/applied on default output. Do not imply source-only state.
Use bobp make run for future refreshes; it stops old owner before installation.
Do not commit/push/bump without the owner's request. Cleanup remains off until
enabled from the window. Default model gemini-4-hydrogen-low through agy1.5.22;
cached auth reused, ~/.local/bin fallback supports desktop PATH. Private ACP
records are removed best effort on worker retirement/shutdown; crashes can retain
the private namespace. See current guide; earlier per-request removal notes are
historical and superseded by the warm backend.

Unverified: start at login after a real re-login. Follow-ups (Morpheus):
- `make install` while a hold-mode app runs gives Super+Z back to GNOME until the app restarts: quit first.
- Key released before the server connects: captured audio is not sent (`stt_stream.py`).

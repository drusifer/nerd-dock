# Architecture

| Module | Role |
|---|---|
| `main.py` | Entry point: logging and wiring |
| `app.py` | `Adw.Application`: one instance, notifications, timer, signals |
| `actions.py` | The `toggle` and `hold-to-talk` D-Bus actions |
| `talk_mode.py` | Toggle or hold: saved choice, who owns Super+Z, start at login |
| `portal_shortcut.py` | GlobalShortcuts portal: Super+Z press and release |
| `shortcut.py` | Install step: binds Super+Z to `toggle` |
| `window.py` | The window: mic on or off, a switch, Quit |
| `stt_stream.py` | Server address and key; one stream: microphone capture, WebSocket protocol, flush |
| `dictation.py` | The mic switch: a new stream per mic-on; input method activated before, restored after |
| `ibus_engine.py` | IBus input method: activate, commit words, restore. Passes keys through |
| `ibus_restore.py` | Short-lived helper that sets the previous engine after Nerd-Dock exits |

## State

The user sees two states: mic on and mic off. `Dictation.mic_on` is the truth; the app polls
it every 250 ms on the GTK thread, so a stream that gives up (key rejected) shows up without
cross-thread calls.

A `StreamingSTT` is one mic-on period with its own server connection: `RECORDING`, then
`STOPPING` (mic closed, last words arriving), then `STOPPED`. Connecting takes about 20 ms on
the LAN; the connection is released after the final-word flush.
Rapid restarts queue until the previous stream reaches `STOPPED`, which follows
socket close and receiver join. Hold release or another toggle cancels a queued
start. This bounds speech-server concurrency to one connection per app.

## Threads

Each stream has one thread that connects, streams, and reconnects with backoff, and one per
connection that receives words. Stop closes the mic, sends trailing silence and a `Marker`,
then waits for the server to echo it (about 2 s).

## Optional after-stop cleanup (ADR-0007, 2026-12-02)

The window adds a remembered, default-off **Cleanup** preference, independent of
toggle versus hold-to-talk. `app.py` owns the stateful `cleanup` action and updates
processing/recovery controls. `main.py` wires these additions:

| Module | Added responsibility |
|---|---|
| `cleanup_mode.py` | Snapshot the preference per session, drain live words on GTK, schedule bounded cleanup, reject stale results, retain recovery text in memory |
| `text_diff.py` | Character-level changes between original and cleaned text |
| `other_models.py` | Tool-less one-shot Claude CLI call |
| `codex_server.py` | Warm, tool-less `codex app-server`, fresh thread per passage |
| `tinker_cleanup.py` | Inkling-2-Small on Tinker through the `openai` client; no tools offered, key from `~/.config/nerd-dock/tinker.env`, transcript and context leave the machine |
| `model_choice.py` | Saved cleanup model; forwards to that adapter |
| `comparison.py` | Opt-in side-by-side results, memory only |
| `sentence_cleanup.py` | Opt-in: request cleanup per finished sentence while speaking, join in order at the end; the field is still replaced once |
| `mic_name.py` | Name of the system default microphone |
| `audio_level.py` | Microphone loudness on a decibel scale |
| `level_meter.py` | Segmented, color-coded microphone meter |
| `diff_view.py` | Highlighted change view |
| `compare_pane.py` | Two-column grid of model results beside the controls |
| `cleanup.py` | Keep one authenticated ACP server warm, create a fresh session per passage, validate model/output and retire its owned namespace |
| `acp_transport.py` | Serialize bounded JSON-RPC, match request IDs, reject permission/filesystem/terminal requests and enforce deadlines |
| `ibus_engine.py` | Own a native preedit composition for live preview, then finalize the owned raw or corrected passage once without deleting committed text |
| `dictation.py` | Finish cleanup only after the stream's final words; keep the input method active until pending work completes |
| `sounds.py` | Play one desktop sound per status, asynchronously without interrupting dictation |

With Cleanup off, each session queues raw words for immediate main-thread commit.
With Cleanup on, a supported client displays them as an owned inline preedit;
they are not committed document text while the cleanup result is pending.
After mic-off and final stream flush, a worker submits the completed transcript
to Gemini. The selected `gemini-4-hydrogen-low` runs through a warm `agy acp`
process but a fresh ACP session per passage. A production two-passage probe took
2.542 s cold and 1.744 s warm in the same process with distinct session UUIDs;
these are samples, not a latency SLA. One worker request and the latest pending
completed session bound model concurrency. Starting a new
session revokes older automatic correction; late results and results after quit
cannot edit the field. The owned raw preview is finalized once on failure, context
loss/reset, a new session or quit. A valid completion commits only the corrected
owned composition. Clients lacking preedit support receive raw committed words
and explicit cleaned-result recovery instead.

**SEC-004 supersedes the earlier committed-span replacement design.** Real GTK
cursor movement can leave all cached surrounding-text evidence unchanged, so
that evidence cannot authorize relative deletion. Cleanup therefore performs no
deletion or replacement of committed document text. It relies on the input
method's native composition lifecycle for its own visible preview. A cleaned
result can be recovered from the window by explicit copy; raw text is never
duplicated to recover from a cleanup failure. The revised real-client and model
integration evidence passed in actual isolated GTK, including model-corrected
commit, injected cleaner failure, native user navigation/reset and focus-out
original finalization once. Earlier committed-rewrite probes are rejected design
evidence, not acceptance. Programmatic cursor placement can relocate native
composition according to toolkit behavior; not every such move is promised to
cancel cleanup. No universal application or installed-app acceptance is claimed.

The adapter uses `agy` 1.5.22 with cached authentication and ACP v1 JSON-RPC over
stdin/stdout. Cleanup enable/saved-on startup prepares a fresh empty session;
after delivery, background work closes that session and prepares the next. It
never calls session/load/resume. Explicit model configuration is checked, default
customizations are excluded, the cleanup-only profile denies external actions,
and no client file/terminal capabilities are advertised. Permission requests are
answered cancelled; other client requests are unavailable. Reply text is filtered
to the current session and matching request; tool attempts reject the result.

The CLI searches PATH then `~/.local/bin/agy`. Bounds remain 32k input characters,
64k result characters and 512k received bytes per protocol call, with a 20 s request
deadline including lock/preparation wait. Timeout or Quit kills the owned process
group; cancellation rechecks spawn registration races and cannot respawn. After
32 sessions the server is retired to bound closed-session caches/records. Permission
rules are not an OS sandbox. See the warm-ACP receipt in `agents/neo/`.

Nerd-Dock sends transcripts to Gemini only for enabled, nonempty, non-sensitive
completed sessions within its limit. It retains no transcript history and logs
no transcript/model bodies. The process cwd/profile/log and records live in an
owned mode-0700 temporary `~/.gemini/nerd-dock-cleanup-*` namespace. Safe diagnostics
log phases, lengths, model duration and static skip/preview invalidation reasons;
key values and transcript content are never logged. Failure/recovery notifications
remain visible with the window hidden; applied/unchanged status remains in the window.
Records can remain until process retirement or Quit; teardown removes only that namespace, best
effort. Crash residue and Google service-side retention remain explicit limits;
other CLI conversations/settings/authentication are untouched. One observed warm
process used 260,920 kB resident memory (about 255 MiB); an actual cancel returned in
0.0004 s and its group/namespace were gone within 3 s. No new Python dependency or
build target is added. Earlier source-only delivery was subsequently installed
under the owner's make-run fix request; this warm/cue follow-up has separate
verification/install status and makes no version/commit/push change itself.

Stream feedback is tied to actual successful WebSocket enter and final closed
connection, rather than microphone toggles or received words. `CleanupMode` emits
success feedback only after corrected preview text was applied. One bounded sound
worker coalesces at most three queued cues; paplay/aplay failure disables playback
without failing dictation. Bundled Kenney Interface Sounds (CC0) assets
`click_001`, `click_002`, and `click_003` mark open/closed/applied respectively,
each played once. The downloaded OGG originals are decoded to PCM16 WAV for
paplay/aplay compatibility, with no filtering, synthesis, gain changes or repeated
patterns. Package data includes the WAVs, original license and source credits;
no runtime download or temporary generated audio is needed. Quit stops/reaps
owned playback; late spawn registration is checked against shutdown.

# Architecture

| Module | Role |
|---|---|
| `main.py` | Entry point: logging and wiring |
| `app.py` | `Adw.Application`: one instance, notifications, timer, signals |
| `actions.py` | The `toggle` and `hold-to-talk` D-Bus actions |
| `talk_mode.py` | Toggle or hold: saved choice, who owns Super+Z, start at login |
| `portal_shortcut.py` | GlobalShortcuts portal: Super+Z press and release. The input method also reports Super or z coming up, because GNOME sends no release when Super is let go first |
| `shortcut.py` | Binds Super+Z to `toggle`; drops the Nerd-Dock entry |
| `desktop_setup.py` | `sayso setup`: writes the desktop entry, icon and D-Bus service from `sayso/data/` for the installed executable, removes the Nerd-Dock ones, binds the shortcut. No GTK |
| `server_config.py` | Server address and key from `~/.config/sayso/stt.env`, else the older `~/.config/pi-patch/stt.env`, whose key goes only to its own server. Read for each dictation; a missing or unusable setting is the reason the mic does not open. `save()` writes only edited values to the first file |
| `model_names.py` | Each provider's built-in model and the owner's changes in `~/.config/sayso/models.env`; read for every request. Only a plain model name is used or saved |
| `env_file.py` | Read and change `NAME=value` lines of the settings and key files; other lines are kept, an unreadable file is never replaced |
| `former_name.py` | What is left from the old name: copies `~/.config/nerd-dock` once, whole or not at all, never changing it; the old desktop files and shortcut path |
| `window.py` | The window: mic state, name and level; Hold to talk, Cleanup, Cleanup model and Compare controls; change view, copy, settings errors, Quit; hosts the compare pane |
| `stt_stream.py` | One stream: microphone capture, WebSocket protocol, flush |
| `dictation.py` | The mic switch: a new stream per mic-on; input method activated before, restored after |
| `ibus_engine.py` | IBus input method: activate, commit words, restore. Passes every key through; keys are only compared (releases with Super and z; presses with modifiers and the shortcut, to know the box may have changed) |
| `ibus_restore.py` | Short-lived helper that sets the previous engine after SaySo exits |
| `restart.py` | Asks a running instance to quit and waits, before `make run` reinstalls |

## State

The user sees mic on and mic off, and while on, whether the server is connected.
`Dictation.mic_on`, `connected` and `last_error` are the truth; the app polls them every
250 ms on the GTK thread, so a failure shows up without cross-thread calls. An error stays
after the mic goes off, until the next start.

A `StreamingSTT` is one mic-on period with its own server connection: `RECORDING`, then
`STOPPING` (mic closed, last words arriving), then `STOPPED`. Connecting takes about 20 ms on
a local network; the connection is released after the final-word flush.
Rapid restarts queue until the previous stream reaches `STOPPED`, which follows
socket close and receiver join. Hold release or another toggle cancels a queued
start. This bounds speech-server concurrency to one connection per app.

## Threads

Each stream has one thread that reads the microphone (so the level is true with or without a
server, and the last 5 s are buffered), one that connects, streams, and reconnects with
backoff, and one per connection that receives words. Stop closes the mic, sends trailing silence and a `Marker`,
then waits for the server to echo it (about 2 s).

## Optional after-stop cleanup and prompt command (ADR-0007 to ADR-0015)

The window adds a remembered, default-off **Cleanup** preference, independent of
toggle versus hold-to-talk. `app.py` owns the stateful `cleanup`, `cleanup-model`,
`compare` and `model-on` actions and updates processing, recovery and settings-error
display. `main.py` wires these additions:

| Module | Added responsibility |
|---|---|
| `cleanup_mode.py` | Snapshot the preference per session, drain live words on GTK, parse prompt commands, schedule bounded cleanup/prompt work, reject stale results, retain recovery text in memory |
| `voice_command.py` | Modes (`CLEANUP`, `PROMPT`, `FIX`), fail-closed `validate_mode()` (a model may be given `CLEANUP` or `PROMPT` only, never `FIX`), which modes send context, and anchored linear-time `parse_command()` |
| `prompt_command.py` | Static tool-less `PROMPT_INSTRUCTIONS` |
| `fix_match.py` | `fix OLD to NEW`, standard library only and pure: `parse_request()`, `find_replace()` returning an `Edit(start, end, new)` (`difflib` ratio at least 0.75, words under 4 characters exact, 1 to 3 word runs, best score then nearest the end then shorter, 32,000-character cap) |
| `box_memory.py` | In memory only: what SaySo typed, the app's report and the last dictation; picks what a `fix` searches; after a replacement, `kept_before()` puts the untouched text before the edit back in front of what was typed |
| `fix_delivery.py` | One outcome per `fix`, computed at once: `decide()` returns the `Edit` or why the words are kept (bare, no request, old over three words, case only, no match, nothing to fix); `deliver()` settles an edit as sent, uncertain or pasted |
| `field_replace.py` | The only code that removes committed text and holds the input method for it. BackSpace runs only from the cursor back to the match start (`removed = text[start:]`), then waits and commits `typed = new + text[end:]`; refusals look at that stretch only. On: `ENABLED = True` (owner's acceptance in `agents/switch/accepted-risks.json`) |
| `text_diff.py` | Character-level changes between original and cleaned text |
| `other_models.py` | Tool-less one-shot Claude CLI call |
| `cleanup_error.py` | `CleanupError`, the user-visible reason any cleanup step raises (`cleanup.py` re-exports it) |
| `codex_server.py` | Warm, tool-less `codex app-server`, fresh thread per passage |
| `tinker_cleanup.py` | Inkling (default `Inkling-2-Small`) on Tinker through the `openai` client; no tools offered, key from `~/.config/sayso/tinker.env`, transcript, context and names leave the machine |
| `model_choice.py` | Saved cleanup model; forwards to that adapter |
| `comparison.py` | Opt-in side-by-side results, one box per model, memory only |
| `best_cleanup.py` | Opt-in `Best (Jev)` choice: Jev picks among the checked models' answers; a Jev failure keeps the original |
| `first_cleanup.py` | Opt-in `First` choice: the first good answer from the checked models |
| `model_race.py` | Ask several models at once; shared by `Best` and `First` |
| `jev_judge.py` | One TypeSafe Jev `Choice` over unnamed candidates; key from `~/.config/sayso/typesafe.env`; transcript, context, names, rubric and answers leave the machine. The base URL is fixed in code and the SDK logger is held at WARNING |
| `model_switches.py` | Saved set of unchecked models; unreadable means none is checked and nothing is overwritten |
| `rubric.py` | The built-in ranked cleanup rules, shared by the cleanup models and Jev |
| `rules_file.py` | The rules in use: the owner's `~/.config/sayso/rules.txt`, else `rubric.py`; the data and no-tools guards stay outside it |
| `settings_window.py` | **Settings**: edit the speech server, models, rules and names |
| `fields.py` | Grid of labelled one-line settings that reports only what was edited |
| `text_file.py` | Read settings files whole; write them atomically and owner-only |
| `text_box.py` | The framed, scrolling text view used by **Output text** and **Settings** |
| `names.py` | The owner's names list from `~/.config/sayso/names.txt`, sent with every cleanup request; only a missing file means no names |
| `keyed_client.py` | Shared key lookup, lazy construction and close for the Inkling and Jev clients |
| `mic_name.py` | Name of the system default microphone |
| `transcript.py` | Dictated text kept in memory for copying; `CleanupMode` fills it as words are drained, skipping private fields |
| `transcript_view.py` | **Output text**: titled read-only box with a copy icon |
| `audio_level.py` | Microphone loudness on a decibel scale |
| `level_meter.py` | Segmented, color-coded microphone meter |
| `diff_view.py` | Highlighted change view; click to choose a version (to `Transcript` and clipboard, never the field) |
| `compare_pane.py` | Two-column grid of model results beside the controls |
| `cleanup.py` | The shared instructions, request (`request_text`) and output validation; and the Gemini adapter, which keeps one ACP server warm with a fresh session per passage |
| `acp_transport.py` | Serialize bounded JSON-RPC, match request IDs, reject permission/filesystem/terminal requests and enforce deadlines |
| `ibus_engine.py` | Own a native preedit composition for live preview, then finalize the owned raw or corrected passage once without deleting committed text |
| `dictation.py` | Finish cleanup only after the stream's final words; keep the input method active until pending work completes |
| `sounds.py` | Play one desktop sound per status, asynchronously without interrupting dictation |

With Cleanup off, each session queues raw words for immediate main-thread commit.
With Cleanup on, a supported client displays them as an owned inline preedit;
they are not committed document text while the cleanup result is pending.
After mic-off and final stream flush, a worker passes the completed transcript to the
selected cleaner (`model_choice.py`). `CleanupMode` runs one such worker at a time and
keeps only the latest pending session. Starting a new session revokes older automatic
correction; late results and results after quit cannot edit the field. If the user moves
on after releasing the mic, cleanup still runs and its result goes only to `Transcript`.
Each new dictation clears `Transcript`. The owned raw
preview is finalized once on failure, context loss/reset, a new session or quit. A
valid completion commits only the corrected owned composition. Clients lacking preedit
support receive raw committed words and explicit cleaned-result recovery instead.

**SEC-004 supersedes the earlier committed-span replacement design.** The only
deletion code is the `fix` replacement (ADR-0016), which is switched on. Real GTK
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

Every adapter offers `name`, `available`, `prepare()`, `clean(text, context, *, mode=CLEANUP)` and
`cancel()`. `Best` and `First` offer the same, so the controller does not know it is
using several models. Cleanup instructions come from `rubric.py` (or `rules.txt`), prompt
instructions from `prompt_command.py` (a `fix` never reaches an adapter), and the user turn
from `request_text(text, context, mode)`.

### Several models at once

For `Best` and `First`, `model_race.py` starts one daemon thread per checked,
set-up model, and the cleanup worker reads answers as they arrive.

- `First` returns the first successful answer. `Best` waits for all of them; from 15 s
  after the start it stops once one has succeeded, and it gives up at 40 s. It then asks
  Jev about the distinct answers (5 s timeout, no retry).
- **Stragglers are not cancelled.** They run to their adapter's own deadline (Gemini
  20 s; Claude, Codex and Inkling 30 s). The group limit does not stop them; Quit
  cancels every cleaner. Codex and Gemini serialize their own requests, so a straggler
  can delay the next passage's call to the same model. The one-worker rule does not
  bound how many model calls overlap across passages.
- With **Compare models** on and a single model chosen, `comparison.py` starts its own
  thread for each other checked model. With `Best` or `First` it reads the group's
  answers instead, so no model is called twice.
- Group boxes are built on the GTK thread when the 250 ms poll reads them. Each built
  box is cached until its answer changes; the first character diff of each still costs
  GTK-thread time that grows faster than the text (backlog).

### Settings and failures

Only a missing file counts as "no names" or "nothing unchecked". A `names.txt` that is
unreadable, not UTF-8 or over 4,000 characters raises `CleanupError`. An unreadable
`models-off` checks no model and is never overwritten; that error and a failed save
reach the status line and notify once (`CleanupMode.settings_error`). The saved model
choice does not yet follow this rule: `model_choice.py` silently uses Codex when it
cannot be read (backlog).

### Gemini adapter

The Gemini model (built in: `gemini-4-hydrogen-low`, see `model_names.py`) runs through
a warm `agy acp` process with a fresh ACP session per passage; a changed model replaces
the warm process. A production two-passage probe took 2.542 s cold and 1.744 s warm in the
same process with distinct session UUIDs; these are samples, not a latency SLA.

The adapter uses `agy` 1.5.22 with cached authentication and ACP v1 JSON-RPC over
stdin/stdout. Preparing it makes a fresh empty session; after delivery, background work
closes that session and prepares the next. It never calls session/load/resume. Explicit
model configuration is checked, default customizations are excluded, the cleanup-only
profile denies external actions, and no client file/terminal capabilities are
advertised. Permission requests are answered cancelled; other client requests are
unavailable. Reply text is filtered to the current session and matching request; tool
attempts reject the result.

The CLI searches PATH then `~/.local/bin/agy`. Bounds are 32k input characters (all
adapters), 64k result characters and 512k received bytes per protocol call, with a 20 s
request deadline including lock/preparation wait. Timeout or Quit kills the owned
process group; cancellation rechecks spawn registration races and cannot respawn. After
32 sessions the server is retired to bound closed-session caches/records. Permission
rules are not an OS sandbox. See the warm-ACP receipt in `agents/neo/agy_warm_spike.md`.

The process cwd/profile/log and records live in an owned mode-0700 temporary
`~/.gemini/sayso-cleanup-*` namespace. Records can remain until process retirement
or Quit; teardown removes only that namespace, best effort. Crash residue and Google
service-side retention remain explicit limits; other CLI conversations, settings and
authentication are untouched. One observed warm process used 260,920 kB resident memory
(about 255 MiB); an actual cancel returned in 0.0004 s and its group/namespace were
gone within 3 s.

### Prompt command (ADR-0014, ADR-0015)

When **Cleanup** is on, `CleanupMode.finish` checks stream failure, input overflow
(>32,000 characters), and private/password fields (both sticky `token.sensitive` and
live `entry.private_field`, clearing `Transcript` on sensitive skip) before calling
`voice_command.parse_command()`. A completed dictation starting with the standalone
word `prompt` (case-insensitive, optional leading whitespace, followed by space or
separator punctuation — excluding hyphenated compounds, filenames, identifiers, and
prefix words) switches the session to `mode="prompt"` and strips the trigger. A bare
`prompt` with no body skips LLM, Jev, Compare, and `names.txt` reads, invalidates the
preview once, and reports why.

- **Shared `mode` contract and trust boundary:** `clean()`, `JevJudge.pick()`,
  `Comparison.start()`, `Race`, and `candidates()` take an explicit `mode` parameter
  validated fail-closed by `validate_mode()`. In prompt mode, `CleanupMode._launch`,
  `request_text()`, and `JevJudge.pick()` unconditionally omit field `context` and
  `rules.txt`/`rubric.RULES` to block indirect prompt injection and proofreading refusals,
  while keeping `names.txt` as JSON-encoded spelling reference data with fail-loud
  `CleanupError` validation. `validated_text()` rejects empty, >64,000-character, C0
  (other than `\n`, `\t`, `\r`), DEL (`0x7F`), and C1 (`0x80`–`0x9F`) output.
- **Adapter isolation and hardening (SEC-009, SEC-010):**
  - **Codex (`codex_server.py`):** keeps one warm `codex app-server` and passes
    `baseInstructions=instructions(mode)`, `developerInstructions=""`, and
    `approvalsReviewer="user"` per ephemeral `thread/start`. Disables 18 tool/capability
    features (`DISABLED`), applies 8 `-c` overrides (`CONFIG_OVERRIDES`, disabling
    `web_search`, inherited `developer_instructions`, `AGENTS.md` via
    `project_doc_max_bytes=0`, history persistence, and environment/apps/permissions/collaboration
    instructions) plus per-MCP disables; `_collect()` rejects server-initiated JSON-RPC
    requests (`"id" in message`), filters notifications by `threadId`, and enforces a
    cumulative `MAX_BYTES` (2 MB) cap per turn; `clean()` pre-validates `request_text()`
    and bounds `_io_lock` to the request deadline.
  - **Gemini (`cleanup.py`, `AgyCleaner`):** tracks the full written profile
    (`_profile_text(mode)` with mode-specific frontmatter description and `instructions(mode)`)
    and resets the owned process group and temporary `~/.gemini/sayso-cleanup-*`
    namespace whenever mode or rules change, while keeping consecutive same-mode calls
    warm (`_reset()` clears `_profile`); pre-validates `request_text()` before touching
    the warm server.
  - **Claude (`other_models.py`, `ClaudeCleaner`):** one-shot subprocess passes
    `--permission-prompts none` alongside `--safe-mode`, `--tools ""`,
    `--strict-mcp-config`, `--setting-sources ""`, `--no-session-persistence`,
    `--disable-slash-commands`, and `--system-prompt instructions(mode)`; pre-validates
    before spawn and caps stdout (`_communicate_bounded`, `MAX_CLI_BYTES`) with
    process-group `SIGKILL` on overflow or timeout.
  - **Inkling (`tinker_cleanup.py`, `InklingCleaner`):** sends no `tools`, pre-validates
    before `_connect()`, and clamps `logging.getLogger("openai")` to `WARNING` in
    `_create()`.
- **Multi-model, Jev prompt rubric, and plain Compare rendering:** `FirstCleaner` and
  `BestCleaner` key `_latest` by `(text, mode)` and clear `_latest` on `cancel()`.
  `JevJudge.pick(..., mode=PROMPT)` uses `PROMPT_QUESTION` over
  `{"prompt": text, "speakers_names_and_terms": known_names()}` (judging accuracy,
  directness, completeness, and clarity while penalizing filler, unnecessary refusals,
  and tool/file claims); a single distinct answer skips Jev, and Jev failure keeps the
  original text without silent substitution. `Comparison` formats prompt answers as
  plain untagged `((SAME, answer.strip()),)` runs (no character diff, no `"No changes"`
  label).
- **Delivery, UI scroll reset, and complexity hygiene:** In prompt mode, `CleanupMode`
  skips the `"No edits needed."` shortcut in both `_accept()` and `_keep_aside()`,
  sets `diff = ()`, uses mode-specific copy (`_COPY`: `"Evaluating prompt…"`,
  `"Answer inserted."`, `"Copy answer"` on recovery), and drains `_results` / resets
  memory on `shutdown()`. `TranscriptView.show_text()` guards live scroll-to-end with
  `bool(self._shown) and text.startswith(self._shown)` and resets `vadjustment` to
  `get_lower()` before `scroll_mark_onscreen(start_mark)` on full replacement so
  multi-line answers open at line 1. Extracting `_is_private`, `_skip_reason`,
  `_skip_session`, `_prepare_command`, and `_COPY` reduced `CleanupMode.finish` from
  radon grade C to B (9).

### Fix command (ADR-0016)

`fix` is a command, not a model mode: `fix OLD to NEW` is a local find and replace. No model,
Jev, provider, `names.txt` or `rules.txt` is involved, so nothing about a `fix` leaves the
machine, and **Compare models**, **First** and **Best (Jev)** do not apply. `CleanupMode`
reads the target from `box_memory` when the dictation ends, `fix_delivery.decide()` parses the
request and calls `fix_match.find_replace()`, and the outcome is settled at once. A `fix` that
is not a request, has no target or no match keeps the spoken words as dictated. The design is in
`docs/sprints/ARCH_SPRINT5.md`. Replacement in the field is on: where the guards allow, the
spoken words and old text are removed with BackSpace and the correction is typed. Otherwise
delivery is by **Output text**, the marked change view (scrolled to the first change) and the
clipboard, and the preview of the spoken words is discarded. A wrong near match can silently change words
the owner did not mean to change; **Copy old text** is the recovery.

### Data and diagnostics

Transcripts and prompts leave the machine only for enabled, nonempty, non-sensitive
completed sessions within the limit, to the providers in use (ADR-0009). SaySo
saves no transcript history (**Output text** is memory only and cleared on Quit) and
logs no transcript, prompt, or model bodies. Logs carry
phases, mode (`cleanup`, `prompt` or `fix`), lengths, model names, durations, Jev's winning
probability, error types and
static skip/preview invalidation reasons. Failure/recovery notifications remain visible
with the window hidden; applied/unchanged status remains in the window. The runtime
dependencies added for cleanup are `openai` and `typesafe-sdk`.

Stream feedback is tied to actual successful WebSocket enter and final closed
connection, rather than microphone toggles or received words. `CleanupMode` emits
success feedback only after corrected preview text was applied. The cues are the
desktop's own freedesktop sounds, found in `/usr/share/sounds` or the toolbox host's
copy; the package bundles none. One sound worker keeps a bounded queue of at most four
coalesced cues and plays them with `paplay`; a missing player or file, or a failed
playback, leaves dictation unaffected; a failed playback loses only that cue. Quit stops/reaps owned playback; late spawn
registration is checked against shutdown.

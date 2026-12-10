# Engineering lessons

The app is now SaySo (formerly Nerd-Dock; ADR-0017). Code references use the current `sayso/` paths.

## [2026-12-02] Own native composition instead of deleting from cached cursor proof

> **Tags:** #InputMethods #GTK #Morpheus #Trin

### Context

Cleanup mode needed visible dictated words followed by a grammatically corrected
passage. The first design committed words immediately and tried to validate their
span from IBus surrounding-text/cursor snapshots before a delayed native delete.

### Observation and Cause

Mocked snapshots and a protocol client passed, but actual Gtk.Entry could move
its cursor without refreshing surrounding text or the engine cursor-location
hook. Equality against a cached expected snapshot did not establish the client's
current deletion location. The destructive operation therefore remained unsafe.

### Rule

When delivering delayed text changes through an input method, do not treat cached
surrounding text as authority to delete application text. Prefer native ownership
of the visible composition and a single corrected/original commit. Verify the
real toolkit's reset/focus behavior and exactly-once fallback before acceptance.
Keep live visibility and commitment timing explicit in the user interface.

### Evidence and Scope

- **References:** ADR-0007; SEC-004; `agents/neo/input_rewrite_spike.md`;
  `docs/sprints/UAT_PLAN_SPRINT2.md`.
- **Applies when:** asynchronous IME processing or replacing an implementation
  behind a mocked text-entry contract. Arbitrary programmatic cursor movement
  retains toolkit-native composition semantics; universal app behavior is not
  inferred from one client.

## [2026-12-05] GNOME's shortcut portal sends no release when Super comes up before Z

> **Tags:** #Portal #GNOME #HoldToTalk #Neo #Trin

### Context
Hold to talk binds Super+Z through the GlobalShortcuts portal and ends the dictation on the
portal's `Deactivated` signal (ADR-0006).

### Observation and Cause
The owner reported that hold to talk did not stop. It was not reproduced at first, and the cause
stayed unconfirmed while press and release logging was added. The confirmed behavior, recorded
in the code: GNOME sends no `Deactivated` when Super is let go before Z. The release of a
two-key shortcut depended on the order the keys came up.

### Rule
When a feature depends on a key release from a desktop portal, try every release order on the
real desktop, and log press and release so a missing event can be seen. Do not assume a press
is always followed by a release signal.

### Evidence and Scope
- **References:** ADR-0010; SEC-008; `sayso/portal_shortcut.py` (`key_up`);
  `agents/CHAT.md` 2026-12-03 22:28 and 2026-12-04 11:23.
- **Applies when:** using GlobalShortcuts or any press/release pair for a held action. Observed
  on the owner's GNOME desktop; other desktops and versions were not checked.

## [2026-12-05] Fix the bug; do not add a fallback around it

> **Tags:** #Process #FailLoud #All

### Context
The missing release left the mic open. Elsewhere in the same sprint, read errors in the names
list and model checkboxes were swallowed.

### Observation and Cause
A watchdog fallback was considered for the release and the owner rejected it: the bug was to be
fixed. The swallowed errors were the same habit: a default stood in for a failure, so nothing
showed that the real cause was still there.

### Rule
When something fails, find the missing signal or the failing read and fix that, or report it.
Do not propose a timer, watchdog or silent default that hides it. Ask the owner before adding
any fallback.

### Evidence and Scope
- **References:** ADR-0010; ADR-0013; `agents/morpheus/state.md` (2026-12-05); Morpheus finding
  M2 in `agents/CHAT.md`.
- **Applies when:** a fix for a defect would work around it instead of removing its cause.

## [2026-12-05] A dictated message that muses is not a go-ahead

> **Tags:** #Process #Conductor #All

### Context
The owner often writes to the team by dictating, so messages can read as thinking aloud.

### Observation and Cause
A dictated message thought aloud about spoken punctuation. The agent took it as a request and
added a paragraph about it to the cleanup prompt; the owner replied that it had only been a
suggestion. The cause: the agent did not separate exploring an idea from asking for a change.

### Rule
When a dictated message wonders about or floats an idea, answer it and ask whether to proceed.
Change code, settings or git state only on a clear request.

### Evidence and Scope
- **References:** conductor's account of the Sprint 3 session, 2026-12-05; the punctuation
  rules were added later, on a clear request (`sayso/rubric.py`).
- **Applies when:** a user message is exploratory, especially when dictated.

## [2026-12-05] Do not recompute expensive views on a GTK polling timer

> **Tags:** #GTK #Performance #Neo #Morpheus #Trin

### Context
The comparison boxes for `Best` and `First` are read from the group's answers every time the app
polls (250 ms, on the GTK thread).

### Observation and Cause
Every read rebuilt every box, including a character-level diff per model, even after all answers
were in. On synthetic text with four boxes one pass took about 0.13 s at 1,500 characters,
0.67 s at 3,000 and 3.0 s at 6,000, which would freeze the window. Single-model comparison did
each diff once on a worker thread; the new path moved it onto a poll. Tests with short strings
passed.

### Rule
A getter called from a UI poll must be cheap on repeat calls: cache by the immutable input (here
the frozen `Candidate`), do heavy work off the GTK thread, test that a second read does not
recompute, and time it with realistically long text.

### Evidence and Scope
- **References:** Morpheus M1 and Trin D1 (`docs/sprints/UAT_PLAN_SPRINT3.md`);
  `sayso/comparison.py` (`_cached_box`). After the fix later polls take 0.01 to 0.02 ms; the
  first diff of each box still runs on the GTK thread (about 430 ms at 4,133 characters).
- **Applies when:** adding data to anything refreshed by a `GLib.timeout_add` callback.

## [2026-12-08] Verify tool-less CLI sandboxing with offline config/read, not just flags

> **Tags:** #Security #CLI #Switch #Neo #Trin

### Context
While designing Sprint 4 prompt mode — where spoken text is evaluated as instructions — the
default `CodexCleaner` adapter (`sayso/codex_server.py`) relied on 10 `--disable` tool flags
and `sandbox="read-only"` / `approvalPolicy="never"` to keep `codex app-server` tool-less.

### Observation and Cause
Running `codex features list` and an offline `codex app-server` `config/read` probe against an
isolated `CODEX_HOME` containing synthetic `config.toml` and `AGENTS.md` (zero network calls) on
`codex-cli 0.174.0` revealed 8 default-on capabilities still enabled (`view_image`, `sleep_tool`,
`remote_plugin`, browser, and MCP features), plus inherited `developer_instructions`,
`project_doc_max_bytes=32768` (`AGENTS.md` loading), `history.persistence="save-all"`, and
`include_environment_context=true`. The cause: denylist CLI flags drift as upstream CLIs add new
default-on features and inherit user config unless explicitly overridden.

### Rule
When wrapping an external agent CLI in a tool-less mode — and whenever that CLI is upgraded — run
an offline binary probe (`features list` / `config/read` or `--help` against a synthetic config
directory) to verify effective runtime settings instead of trusting an existing denylist. Pair CLI
overrides with protocol-level enforcement (reject server-initiated `"id"` requests, filter by
`threadId`, and cap cumulative turn bytes).

### Evidence and Scope
- **References:** `SEC-009` (`agents/switch/findings/2026-12-08-codex-tool-and-transport-hardening.md`);
  `sayso/codex_server.py` (`DISABLED`, `CONFIG_OVERRIDES`, `_collect`);
  `tests/test_codex_server.py`; `docs/sprints/UAT_PLAN_SPRINT4.md` (`UAT-P1-04`).
- **Applies when:** hardening or upgrading any external LLM CLI adapter (`codex`, `claude`, `agy`)
  that relies on denylist flags or inherits user configuration files.

## [2026-12-08] Reset Gtk.TextView vadjustment before scroll_mark_onscreen on full replacement

> **Tags:** #GTK #UI #Neo #Smith

### Context
In Sprint 4, **Output text** (`TranscriptView`) needed to scroll to the bottom during live word
appends while opening full multi-line prompt answers at line 1 inside its framed
`Gtk.ScrolledWindow` (`sayso/text_box.py`, `top_margin=8`).

### Observation and Cause
After scrolling down during live dictation, calling `self.view.scroll_mark_onscreen(start_mark)`
alone left `vadjustment` at `14.0` instead of `0.0`, clipping the top margin above line 1.
Separately, checking only `text.startswith(self._shown)` matched `"".startswith("")` on initial
multi-line text from empty, jumping straight to the bottom. The cause: `scroll_mark_onscreen`
scrolls only the minimum distance needed to place the text iter's line rectangle in view, ignoring
the `Gtk.TextView`'s `top_margin`, and an empty string is a prefix of every string.

### Rule
When replacing text in a scrolled `Gtk.TextView` that has top margins, guard live-append detection
with `bool(self._shown) and text.startswith(self._shown)`, and on full replacement explicitly
reset `vadj.set_value(vadj.get_lower())` before calling `scroll_mark_onscreen(start_mark)`.

### Evidence and Scope
- **References:** `sayso/transcript_view.py` (`TranscriptView.show_text`);
  `sayso/text_box.py` (`top_margin=8`); `tests/test_cleanup_window.py`
  (`test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`);
  `agents/neo/state.md` (2026-12-08); Smith Gate 2 Note #1.
- **Applies when:** replacing multi-line content in a GTK 4 `Gtk.TextView` with non-zero margins
  inside a `Gtk.ScrolledWindow`.

## [2026-12-08] Locked GNOME Wayland sessions stall frame-clock-dependent GTK widget tests

> **Tags:** #GTK #Wayland #Testing #Tank

### Context
During Sprint 4 closeout `sdlc-check`, Tank ran the real-GTK test suite on the desktop display
while GNOME ScreenSaver was active (`GetActive=true`).

### Observation and Cause
Two real-GTK widget tests in `tests/test_cleanup_window.py`
(`test_real_cleanup_action_persists_and_is_independent` and
`test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`) failed while the screen
was locked (`323 passed, 2 failed, 1 skipped`), while the identical tree passed `325 passed, 1
skipped` on the unlocked display during Trin's Phase 3 UAT and `304 passed, 22 skipped`
displayless. The cause: GNOME/Wayland pauses or throttles frame callbacks while the lock screen is
active, stalling GTK 4 switch animations and `Gtk.ScrolledWindow` scroll settlement past short
test main-loop pumps.

### Rule
Before diagnosing failures in real-GTK animation or scroll tests, check whether the GNOME screen
is locked; run real-GTK tests with the desktop unlocked, or run the displayless suite
(`env -u DISPLAY -u WAYLAND_DISPLAY XDG_RUNTIME_DIR=<empty>`) when headless verification suffices.

### Evidence and Scope
- **References:** `docs/SDLC.md` §9 and `Last verified` (2026-12-08); `agents/tank/state.md`
  (2026-12-08); `tests/test_cleanup_window.py`; `docs/sprints/UAT_PLAN_SPRINT4.md` (Phase 3
  Quality Gates).
- **Applies when:** running real-GTK widget tests (`tests/test_cleanup_window.py`) against a live
  GNOME Wayland session.

## [2026-12-09] Ask whether a model is needed before designing around one

> **Tags:** #Design #Process #Morpheus #Cypher

### Context
Sprint 5 built `fix` as a third model mode (ADR-0014 `FIX`): a cleanup model read the spoken
description and rewrote the text, with Jev, providers, context sharing and a model-output
validator around it.

### Observation and Cause
The owner pointed out that the words to change are already known from speech recognition, so
`fix OLD to NEW` is a find and replace. The model added a wait, sent text away, could reword
beyond the request and needed several guards. The question "does this need a model?" was never
asked; the design started from the model the app already had.

### Rule
Before designing a feature around a model, ask whether a deterministic local step does the job.
Prefer the local step when the input already names what to change.

### Evidence and Scope
- **References:** ADR-0016 (amended 2026-12-09); `sayso/fix_match.py`;
  `sayso/fix_delivery.py`; `docs/sprints/ARCH_SPRINT5.md`.
- **Applies when:** a new voice command or text edit is specified in terms of "the model does X".

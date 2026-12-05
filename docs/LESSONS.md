# Engineering lessons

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
- **References:** ADR-0010; SEC-008; `nerd_dock/portal_shortcut.py` (`key_up`);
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
  rules were added later, on a clear request (`nerd_dock/rubric.py`).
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
  `nerd_dock/comparison.py` (`_cached_box`). After the fix later polls take 0.01 to 0.02 ms; the
  first diff of each box still runs on the GTK thread (about 430 ms at 4,133 characters).
- **Applies when:** adding data to anything refreshed by a `GLib.timeout_add` callback.

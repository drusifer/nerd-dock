# Decisions

Architecture decision records for SaySo, newest last. Recorded by Oracle; decided by Morpheus with the owner.

## ADR-0001: Commit dictated text through an IBus input-method engine

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** On Wayland an app cannot send keystrokes to other apps. Today Nerd-Dock uses `ydotool`, which needs `/dev/uinput` and a root-like daemon. The RemoteDesktop portal can inject keystrokes, but it is a remote-control mechanism and still fakes key presses.

**Decision.** Nerd-Dock registers an IBus engine and commits recognised words with `commit_text`. Key events pass through untouched.

**Alternatives.**
- `ydotool`: works everywhere, but needs raw device access.
- RemoteDesktop portal: sanctioned, but it fakes keys, depends on keyboard layout, and shows a remote-control prompt.

**Consequences.**
- No device access is needed, and text arrives as text.
- Chromium and Electron apps on native Wayland need `--enable-wayland-ime`.
- The engine sees key events, so it must never log them.

## ADR-0002: Host install, no Flatpak

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** The Flatpak sandbox exposes only IBus's client side (`CreateInputContext`, via `org.freedesktop.portal.ibus`), so an engine cannot register from inside it.

**Decision.** Nerd-Dock stays a host install (`make install` via pipx), with its desktop file and IBus component installed alongside.

**Alternatives.**
- Flatpak with a separate host engine: two installs, with D-Bus plumbing between them.
- Flatpak with host-bus access: unverified, and it weakens the sandbox.

**Consequences.** One install, but no sandbox and no Flathub distribution.

## ADR-0003: Window plus Shell extension instead of the AppIndicator tray

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus
*   **Date**: 2026-11-28

**Context.** GNOME's Status Icon Migration guidelines say status icons "should be avoided" and that all functionality should be reachable from the app's windows. A top-bar icon is possible only from GNOME Shell code.

**Decision.** Nerd-Dock uses:
- a libadwaita window for all controls;
- `GApplication` notifications;
- portal shortcut and background status;
- a small Quick Settings extension for the live-microphone icon and toggle.

AppIndicator is removed.

**Alternatives.**
- Keep AppIndicator: depends on a third-party extension and a deprecated library.
- App only, with no icon: no always-visible microphone state.

**Consequences.** There is a GJS component to maintain per GNOME release.

## ADR-0004: `org.gtk.Actions` as the app↔extension contract

*   **Status**: Accepted
*   **Deciders**: Morpheus
*   **Date**: 2026-11-28

**Context.** The extension must read the dictation state and toggle it.

**Decision.** The app exports its `GApplication` actions, including a stateful `state` action (type `s`). The extension uses `org.gtk.Actions` (`DescribeAll`, `Changed`, `Activate`) on `io.github.drusifer.NerdDock`.

**Alternatives.** A custom D-Bus interface: more code, and duplicates what `GApplication` already exports.

**Consequences.**
- No new interface to define or version.
- `gapplication action` keeps working for scripts and GNOME custom shortcuts.

## ADR-0005: Two states, and a server connection only while the mic is on

*   **Status**: Accepted
*   **Deciders**: Owner
*   **Date**: 2026-11-28

**Context.** Pause left the mic open and held a server slot (`batch_size` 2). The server drops a connection after 120 s without audio. Reconnecting measured about 20 ms (65 ms to first processing).

**Decision.** Super+Z opens and closes the mic; there is no pause, resume or cancel. Each mic-on makes its own connection, closed after the last words arrive. Nerd-Dock itself keeps running until Quit.

**Alternatives.** Hold one connection while running, with a keep-alive frame each minute: more state for a saving too small to notice.

**Consequences.** The mic indicator is off whenever Nerd-Dock is not listening, and no slot is held. This supersedes the `state` action contract of ADR-0004: the only actions are `toggle` and `quit`.

## ADR-0006: Hold to talk through the GlobalShortcuts portal

*   **Status**: Accepted; release detection amended by ADR-0010
*   **Deciders**: Owner
*   **Date**: 2026-12-02

**Context.** A GNOME custom keybinding only reports the press. The portal reports `Activated` and `Deactivated` for Super+Z (checked on the owner's machine), re-sending `Activated` on key repeat, and only while the custom keybinding no longer holds the key.

**Decision.** Toggle mode is unchanged. Hold mode clears the custom keybinding, binds Super+Z through the portal, and restores the keybinding on quit. `toggle` can then only turn the mic off.

**Alternatives.** The portal for both modes: Super+Z could no longer start Nerd-Dock.

**Consequences.** In hold mode Super+Z does not start Nerd-Dock, so an autostart entry starts it at login. After an unclean exit the key stays unbound until Nerd-Dock is opened. This adds a third action to ADR-0005's list.

## ADR-0007: Visible native preview followed by optional after-stop cleanup

* **Status:** Accepted; shipped in v0.4.0. Model choice and data recipients amended by ADR-0008 and ADR-0009, cleanup behavior by ADR-0011
* **Deciders:** Owner (behavior and Gemini/agy preference), Morpheus (boundaries)
* **Date:** 2026-12-02

**Context.** The owner wants words visible while speaking, then proper grammar
when stopping, with a separate Cleanup switch. Buffering invisible text until
cleanup finishes would violate that feedback requirement. The first design tried
to rewrite committed words from cached IBus surrounding-text evidence. A real
Gtk.Entry probe demonstrated cursor movement without refreshing that evidence;
SEC-004 blocks using it to authorize deletion.

**Decision (revised after runtime evidence).** Cleanup-off keeps immediate live
commits. Cleanup-on uses native visible IBus preedit, owned by the input method,
while words arrive. Snapshot preference per session, wait for final transcription
flush and call Gemini through a bounded isolated `agy` adapter. Replace the owned
preview with one corrected commit; do not delete or rewrite committed document
text. Focus/user interaction, new session, failure and quit finalize the original
preview once and invalidate later corrected delivery. The window explains preview
versus immediate-commit timing. Recovery offers cleaned text explicitly if its
preview was already finalized. CLI tool restrictions and retention behavior must
be tested, not inferred from a prompt.

**Alternatives.** Invisible buffering then insertion: rejected because live words
must remain visible. Blind backspace/delete replay: cannot prove which text it
destroys. Cached surrounding-text guarded deletion: rejected by real-client
SEC-004 evidence. Visible native preedit: selected because it preserves visible
feedback and avoids destructive application-text guesses; real GTK focus/error
behavior still requires acceptance evidence.

**Consequences.** Cleanup-on words may appear with the toolkit's composition
decoration until committed after stopping. The input method owns that preview,
so unrelated committed text is never deleted. Native preedit support is client
dependent and must be documented. New sessions remain responsive; stale results
cannot commit into another field. No transcript is sent as a shell argument or
written by Nerd-Dock to history. External CLI/service data handling and failed-
request/crash local-record residue are disclosed; no zero-retention claim is made.

**Verification.** Synthetic `agy` model/permission/storage probe; deterministic
session/failure tests; actual GTK native preview followed by corrected/original
commit, preserving prefix/suffix; focus/new-session/quit/error exactly-once tests;
no native delete path; full existing quality gates. SEC-004 remains open until
that removal and real-client behavior are reviewed.

## ADR-0008: Selectable cleanup providers, plus Best (Jev) and First

*   **Status**: Accepted. Amends ADR-0007 (Gemini only).
*   **Deciders**: Owner (features, default), Morpheus (review)
*   **Date**: 2026-12-05
*   **Related**: ADR-0009; `agents/CHAT.md` 2026-12-03 and 2026-12-04; `docs/sprints/UAT_PLAN_SPRINT3.md`

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

Cleanup used one model. The owner's plans run out of tokens, and the owner wants to try other
models and use whichever serves a passage best.

### Decision drivers

- Keep working when one plan is exhausted, without sending text to a provider unasked.
- Short wait after the mic goes off.
- Failure keeps the original words.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Gemini only | One adapter, one recipient | No way around a usage limit | Replaced |
| One selectable model (Codex, Claude, Gemini, Inkling) | One recipient per passage; owner decides | Manual switching | Chosen; Codex is the default |
| Automatic fallback to another model | No manual switching | Sends text to a provider the owner did not pick for that passage | Not built |
| `Best (Jev)`: ask the checked models, Jev picks | A judged choice among answers | Waits for the slow models; every provider plus TypeSafe gets the text | Chosen as an option |
| `First`: first good answer wins | Short wait, tolerates a failing model | No quality judgment; every checked provider is used | Chosen as an option |

### Decision

All four adapters share one interface and one instruction text. `Best (Jev)` and `First` are
further entries in **Cleanup model** that implement the same interface over the checked models.

- Jev sees unnamed candidates. Identical answers count as one candidate.
- A single distinct answer is used without asking Jev, and the window says so.
- A Jev failure keeps the original text; no answer is chosen for Jev.
- `Best` stops waiting 15 s after the start once one model has succeeded, with a 40 s limit.
- Slower models are not cancelled; their answers can still fill the comparison boxes (`First`).

### Consequences

- **Expected benefit:** the owner can switch, compare and combine models without code changes.
- **Costs or risks:** more recipients and plan usage; stragglers can delay the next passage; a
  second third-party SDK (`typesafe-sdk`), unlocked and unaudited (SEC-007). The saved choice
  still falls back to Codex silently when unreadable (backlog, high priority).

## ADR-0009: Dictation goes only to the providers in use, controlled by choice and checkboxes

*   **Status**: Accepted. Extends ADR-0007's data-handling statement.
*   **Deciders**: Owner (features), Morpheus, Switch (review)
*   **Date**: 2026-12-05
*   **Related**: SEC-005, SEC-006; `agents/switch/reviews/2026-12-05-closeout-best-first-names.md`

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

With several models, transcript, field context (up to 8,000 characters), names list and, for
Jev, candidate answers can leave the machine to several parties.

### Decision drivers

- The owner must be able to tell and limit who receives dictation.
- Private fields send nothing; transcripts are not logged or stored by Nerd-Dock.
- Environment variables must not redirect or log Jev requests.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Send only to one selected model | Smallest exposure | Rules out Best, First and comparison | Kept as the single-model default only |
| Choice plus per-model checkboxes, Compare off by default | Explicit control; saved | The owner must read what each choice sends | Chosen |
| Confirm recipients on every passage | Hard to miss | Breaks hands-free dictation | Not built |

### Decision

Recipients are: the chosen model; every checked model under `Best (Jev)`, `First` or **Compare
models**; and TypeSafe under `Best (Jev)`. Unchecking a model removes it, except a single chosen
model, which always runs. The Jev base URL is fixed in code and the SDK logger is held at
WARNING. The user guide and README state the recipients.

### Consequences

- **Expected benefit:** one rule for who receives text.
- **Costs or risks:** every model is checked until unchecked, so a first use of `Best` or
  `First` reaches every set-up provider. Provider retention is outside Nerd-Dock's control.
  The silent Codex fallback for an unreadable choice breaks this rule (backlog, high priority).

## ADR-0010: The input method also reports the hold-to-talk release

*   **Status**: Accepted. Amends ADR-0006; narrows SEC-001 and ADR-0001's pass-through rule.
*   **Deciders**: Owner, Morpheus, Switch (review)
*   **Date**: 2026-12-05
*   **Related**: SEC-001, SEC-008; `nerd_dock/portal_shortcut.py`, `nerd_dock/ibus_engine.py`

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

GNOME's GlobalShortcuts portal sends no `Deactivated` when Super is let go before Z, so hold to
talk kept the mic open.

### Decision drivers

- Fix the cause; the owner rejected a fallback.
- Read as little keyboard input as possible, and log or store no key.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Do nothing; tell users to release Z first | No key reading | Mic stays open on a natural release order | Rejected |
| Watchdog or maximum hold time | Closes a stuck mic anywhere | Guesses at a release; can cut off speech | Watchdog rejected by the owner |
| Read keys outside the input method | Works with no field focused | Wider key access (SEC-001) | Rejected in SEC-008 |
| Input method reports Super or Z coming up | Uses events it already receives | Works only with a text field focused | Chosen |

### Decision

`NerdDockEngine` compares key values on releases only, against Super and z, and calls
`PortalShortcut.key_up`, which ends the hold if one is active. Every key still passes through.

### Consequences

- **Expected benefit:** either key can be released first while dictating into a field.
- **Costs or risks:** the engine now reads some key values. With no field focused the mic can
  stay on (SEC-008, open). Live behavior is the owner's report; tests use mocks.

## ADR-0011: Restore what was said, using one ranked rubric and the owner's names

*   **Status**: Accepted. Supersedes ADR-0007's "professional polish" behavior.
*   **Deciders**: Owner, Morpheus (review)
*   **Date**: 2026-12-05
*   **Related**: ADR-0008; `nerd_dock/rubric.py`, `nerd_dock/names.py`

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

Cleanup was instructed to improve clarity, flow and wording. The models and Jev need one
definition of a good result, spoken punctuation, and the right spelling of proper nouns that
speech recognition mishears.

### Decision drivers

- The speaker's meaning and wording come first.
- Models and judge must not apply different standards.
- The owner can add names without a code change.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Keep the "professional polish" prompt | Smoother prose | Rewrites the speaker | Replaced |
| Separate instructions for models and Jev | Each tuned alone | Standards drift apart | Not built |
| One ranked list with GOOD/BAD examples, read by both | One place to change behavior | Restart (reinstall) to apply | Chosen |
| Names built into the code | No file handling | Owner's names would be in the repository | Not built |
| Names in `~/.config/nerd-dock/names.txt` | Edits apply at the next dictation; stays out of the repository | Sent to every provider in use | Chosen |

### Decision

`rubric.RULES` ranks: say what was said; write what was meant (mishearings, names, dictated
punctuation); remove filler and false starts; fix grammar without other rewriting. It is part of
every model's instructions and of Jev's question state. The names list goes with each request.

### Consequences

- **Expected benefit:** one behavior across providers, adjustable by adding an example pair.
- **Costs or risks:** model behavior under the rubric has not been evaluated (UAT-8 checks
  wiring only). Dictated symbols make model-written newlines and `/commands` more likely, which
  matters in a terminal. Names are another piece of personal data sent out.

## ADR-0012: Remove sentence-by-sentence cleanup

*   **Status**: Accepted
*   **Deciders**: Owner, Morpheus (review)
*   **Date**: 2026-12-05
*   **Related**: ADR-0007; commit `8415003` (where it was added)

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

An opt-in mode sent each finished sentence to the model while the owner was still speaking. A
probe about halved the wait after stopping. It added a second request path beside whole-passage
cleanup. The owner asked for its removal: "It was an experiment that didn't pan out."

### Decision drivers

The first is the owner's; the rest are Oracle's reading of the recorded trade-offs:

- The experiment did not pan out.
- One cleanup path for every model choice.
- The model should see the whole passage, including later corrections.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Keep it, default off | Shorter wait after stopping | Cannot fix a false start corrected in a later sentence; weaker paragraphs; several requests; sent sentences stay sent | Removed |
| Clean the whole passage after stop | One request per model; full context | Longer wait | Chosen |

### Decision

`sentence_cleanup.py`, its switch, action and tests are deleted.

### Consequences

- **Expected benefit:** less code and one data path.
- **Costs or risks:** the shorter wait is gone. An old `sentence-mode` settings file may remain
  in the config directory and is ignored.

## ADR-0013: A saved setting or names list that cannot be used is reported, not guessed around

*   **Status**: Accepted
*   **Deciders**: Owner (fail-loud rule), Morpheus, Neo (implementation)
*   **Date**: 2026-12-05
*   **Related**: `nerd_dock/cleanup_error.py`, `nerd_dock/names.py`, `nerd_dock/model_switches.py`; UAT-7, UAT-10

*Recorded 2026-12-05 at Sprint 3 close from the code and review notes, after implementation.*

### Context and problem

An unreadable or oversized names list was silently dropped or truncated, and unreadable model
checkboxes turned every model back on, sending text to providers the owner had unchecked.

### Decision drivers

- Only a missing file means "no setting".
- Never send text on a guess about who may receive it.
- The reason must be visible with the window hidden.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Default silently on any read error | Dictation never interrupted | Wrong recipients or missing names, unnoticed | Rejected |
| Use what can be read (truncate) | Partial benefit | The owner cannot tell what was left out | Rejected |
| Stop the affected step and say why | Nothing happens behind the owner's back | Cleanup is unavailable until the file is fixed | Chosen |

### Decision

A bad `names.txt` raises `CleanupError` and keeps the original text. An unreadable `models-off`
checks no model and is not overwritten; that and a failed save show on the status line and
notify once. `CleanupError` lives in its own module so settings code need not import an adapter.

### Consequences

- **Expected benefit:** failures are visible and no unchecked provider receives text.
- **Costs or risks:** the rule is not yet applied everywhere. `model_choice.py` falls back to
  Codex silently; failed saves of the model choice and compare switch are only logged; a
  dangling `names.txt` symlink counts as no file (backlog).

## ADR-0014: Dispatch prompt mode via an explicit `mode` parameter on the shared adapter contract

*   **Status**: Accepted
*   **Deciders**: Morpheus
*   **Date**: 2026-12-08
*   **Consulted**: Smith (Gate 2), Switch (Gate 2b)
*   **Related**: ADR-0008, ADR-0009; `REQ-PROMPT-1`; `docs/sprints/USER_STORIES_SPRINT4.md`; `docs/sprints/ARCH_SPRINT4.md`

### Context and problem

`REQ-PROMPT-1` adds voice-triggered prompt evaluation (`prompt ...`) across all four LLM adapters
(`AgyCleaner`, `ClaudeCleaner`, `CodexCleaner`, `InklingCleaner`), `ModelChoice`, `FirstCleaner`,
`BestCleaner`, `JevJudge`, and `Comparison`, while keeping ordinary cleanup, recipient controls
(ADR-0009), and single-commit preview delivery (ADR-0007, SEC-004) intact.

### Decision drivers

- Uniform behavior across single models, **First**, **Best (Jev)**, and **Compare models** without
  duplicating orchestration, race/patience logic, timeouts, or error sanitization.
- Explicit mode propagation at every call boundary so a prompt passage can never silently default
  to cleanup (or vice versa).
- Keep `CleanupMode` complexity low (radon grade <= B) and preserve backwards-compatible default
  arguments for cleanup-only callers.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Explicit `mode: Mode = "cleanup"` keyword parameter on `clean()`, `pick()`, `start()`, `candidates()`, and `Race` | Zero duplicated race/timeout/sanitization logic across 8 classes; explicit at every call site; defaults preserve cleanup callers | Small signature update across adapters, orchestrators, and a few strict mock assertions | Chosen |
| Parallel `prompt()` / `pick_prompt()` methods on every adapter, group, judge, and comparison | Separate static call paths | Duplicates length checks, locking, patience/race loops, and error handling across 8 classes (or adds boilerplate forwarding wrappers) | Rejected |
| Separate prompt subsystem (`PromptMode` + parallel adapters/comparison) | Zero edits to cleanup classes | Duplicates IBus preview ownership, worker scheduling, warm CLI process management, and UI wiring; risks double-calling models or diverging security guards | Rejected |

### Decision

Introduce a pure `nerd_dock/prompt_command.py` module defining `CLEANUP = "cleanup"`,
`PROMPT = "prompt"`, `ParsedCommand`, `parse_command()`, and `PROMPT_INSTRUCTIONS`. Extend the
shared contract with an explicit `mode: Mode = CLEANUP` parameter on `clean()`, `JevJudge.pick()`,
`Comparison.start()`, `Race`, and `candidates()` (keying group caches by `(text, mode)`). Every
orchestrator propagates `mode=mode` explicitly to its callees.

### Consequences

- **Expected benefit:** one orchestration, timeout, recipient, and tool-less enforcement pipeline
  serves both cleanup and prompt evaluation with minimal code and low cyclomatic complexity.
- **Costs or risks:** `clean()` now serves two task modes distinguished by `mode`; callers must
  pass `mode` explicitly rather than relying on the default when forwarding requests (enforced by
  mode-propagation unit tests across all adapters, groups, Jev, and Comparison).

## ADR-0015: Prompt-mode trust boundary, warm-adapter isolation, and plain response display

*   **Status**: Accepted
*   **Deciders**: Morpheus
*   **Date**: 2026-12-08
*   **Consulted**: Smith (Gate 2), Switch (Gate 2b)
*   **Related**: ADR-0007, ADR-0009, ADR-0011, ADR-0013, ADR-0014, SEC-004, SEC-009, SEC-010; `docs/sprints/ARCH_SPRINT4.md`

### Context and problem

In cleanup mode, both the spoken transcript and surrounding field context are quoted as untrusted
data under `rules.txt`. In prompt mode, dictated speech intentionally becomes instructions for
the model to evaluate. Reusing cleanup inputs, warm server profiles, or character-diff views would
create indirect prompt injection risks, cross-mode instruction leakage, false refusals, and noisy
slow UI diffs.

### Decision drivers

- Prevent untrusted text already in the focused editor, browser, or terminal from hijacking a
  spoken prompt.
- Guarantee cleanup passages never inherit prompt instructions (and vice versa), including on warm
  persistent servers (`agy acp` and `codex app-server`).
- Keep `names.txt` useful for misheard proper nouns in spoken prompts with fail-loud validation
  (ADR-0013) and zero secret or body logging.
- Keep prompt answers immediately readable in both **Output text** and **Compare models** cells
  without GTK-thread diff overhead or extra window controls.

### Considered options

| Option | Benefits | Costs / risks | Outcome |
|---|---|---|---|
| Exclude field `context` and `rules.txt` in prompt mode; keep `names.txt` as JSON data | Eliminates indirect prompt injection from field contents and false refusals from cleanup rules; preserves proper-noun spelling | Prompts cannot reference surrounding text already in the box ("summarize what's above") | Chosen |
| Send field `context` in prompt mode as reference | Enables "edit/summarize above" prompts | Untrusted browser/terminal/email text can inject instructions into an active prompt evaluation | Rejected |
| Reset warm `agy acp` process on profile/mode change; keep warm `codex app-server` via per-thread `baseInstructions` | Hard process + namespace isolation for Gemini without a second ~255 MiB server; zero restart latency for Codex | ~0.8 s cold restart on Gemini when alternating cleanup ↔ prompt (well within 20 s deadline) | Chosen |
| Run two persistent warm `agy acp` processes (one cleanup, one prompt) | No mode-switch restart | Doubles idle memory (~510 MiB) and doubles temporary namespace/process lifecycle complexity | Rejected |
| Render prompt answers as plain scrollable text (`diff=()` in narrow mode; `((SAME, answer),)` in Compare cells) | Readable multi-line output, O(1) GTK rendering, reuses `ComparePane` click-to-choose/copy/scroll with zero new widgets | `Result.diff` carries a plain `SAME` run for prompt cells (already used for unchanged cleanup) | Chosen |
| Diff prompt answers against the spoken prompt | Reuses cleanup diff path unchanged | Red/green strikethrough noise over unrelated prose and O(N²) GTK-thread `SequenceMatcher` cost | Rejected |

### Decision

1. **Input filtering (defense in depth):** In `PROMPT` mode, `CleanupMode._launch` passes
   `context=""`, and both `request_text()` and `JevJudge.pick()` unconditionally omit field
   context and `rules.txt` / `rubric.RULES`. `names.txt` remains included as JSON-encoded data
   with fail-loud `CleanupError` validation. Private/password fields short-circuit before
   `parse_command()`.
2. **Warm-adapter isolation:** `AgyCleaner` tracks the full written profile (mode-specific
   frontmatter description + `instructions(mode)`) and resets its process and temporary namespace
   whenever the profile changes, keeping identical strict tool-less `_SETTINGS` and frontmatter
   restrictions. `CodexCleaner` keeps its warm server and passes `instructions(mode)` per
   ephemeral `thread/start`. `ClaudeCleaner` and `InklingCleaner` remain per-passage isolated.
3. **Plain response display & mode-specific copy:** Prompt answers skip the `"No edits needed."`
   shortcut, set `CleanupMode.diff = ()` (showing the answer in **Output text**, scrolled to line
   1 on full replacement), show `((SAME, answer),)` in `ComparePane` cells, and use distinct
   prompt UI copy (`"Evaluating prompt…"`, `"Answer inserted."`, `"Copy answer"` on recovery).

### Consequences

- **Expected benefit:** strong isolation between cleanup and prompt modes, zero indirect injection
  from unfocused/surrounding editor text, zero GTK diff cost for long multi-line answers, and zero
  new window controls on the 420 px layout.
- **Costs or risks:** alternating between cleanup and prompt on Gemini pays one ~0.8 s warm-server
  restart; prompts are strictly single-turn and cannot read text already in the focused field.


## ADR-0016: Fix command, a local find and replace delivered by paste or forwarded BackSpace

*   **Status**: Accepted. Replacement is on (`field_replace.ENABLED = True`) since 2026-12-09: the owner accepted the risk below, recorded in `agents/switch/accepted-risks.json` (SEC-011, expires 2027-03-09). A wrong removal or expiry turns it off. Amends ADR-0007's never-delete rule for `fix` only. Amended 2026-12-09: no model (supersedes the ADR-0014 `FIX` mode of the 2026-12-08 text), and, after the owner's try in an app with no inline preview, the spoken words are removed too when they landed in the box, and the watch is 30 seconds.
*   **Deciders**: Owner (feature; in-field replacement, automatic with no extra key; no cleanup model, 2026-12-09), Morpheus
*   **Date**: 2026-12-08, amended 2026-12-09 (twice)
*   **Consulted**: Smith re-check (approve), Switch re-check (no blocking findings; C1-C4; re-check of the Phase 5 amendment pending)
*   **Related**: ADR-0007, ADR-0009, SEC-001, SEC-004, SEC-011; `docs/sprints/USER_STORIES_SPRINT5.md`; `docs/sprints/ARCH_SPRINT5.md`

### Context and problem

The owner wants `fix` to work like `prompt`: speak, stop, and the box is corrected, in Electron
apps, browsers and terminals. IBus cannot prove what a box holds, and terminals are expected to
report nothing. The owner also saw that a correction needs no model: the words are already
known from speech recognition, so it is always a find and replace.

### Decision drivers

- Automatic in all three kinds of app; paste-only does not meet the requirement.
- Simplest mechanism; cheap guards, not proofs IBus cannot give.
- Nothing about a `fix` should leave the machine, and it should be deterministic and testable.
- No removal until the owner accepts what the guards cannot cover.

### Considered options

| Option | Outcome |
|---|---|
| Local find and replace of `fix OLD to NEW` with standard-library fuzzy matching | **Chosen** |
| A cleanup model reads the description and rewrites the text | Rejected by the owner: needless, slow, sends text away, can reword |
| Forwarded BackSpace over text Nerd-Dock typed or the app reports | **Chosen** for replacement |
| `delete_surrounding_text` | Rejected: GNOME Shell ignores it for clients with no surrounding text |
| Owner selects all, then says `fix` | Rejected by the owner |
| Replace only with proof the whole box was read | Rejected: no such proof exists, so paste only |
| Accessibility (AT-SPI) readback | Not pursued: new access to other apps' text, uneven support |

### Decision

1. **Matching** (`fix_match.py`, `difflib`): OLD, the words before the first `to` or `with`, is
   compared with every run of one to three words in the target, ignoring case, punctuation and
   spaces. A run is confident at a `SequenceMatcher` ratio of at least 0.75, and words of fewer
   than four characters must match exactly. The best score wins, a tie goes to the run nearest the end
   and then the shorter, so an exact match always wins. When OLD equals NEW the best near
   match that is not already NEW is used. One run is replaced; no confident run means nothing changes.
2. `fix` still requires **Cleanup** on, only to share the trigger and the hold with `prompt`; it
   calls no model, Jev or provider, and `Compare models`, **First** and **Best (Jev)** do not apply.
   `validate_mode()` rejects `fix`, so a `fix` that reached a model would fail closed.
3. Nerd-Dock stays the active input method for 30 seconds after a delivery (Cleanup on), so it
   can see keys, focus changes, resets and reports. It is a safety watch only: it notices a key,
   click or paste between a dictation and its `fix`. The owner chose 30 seconds, not 120. The same constant as replacement gates this
   hold (C2); keys are only compared, nothing about them is kept or logged (C1), and `z` is
   exempt only with Super held (C3).
4. The target is the text before the cursor that Nerd-Dock typed or the app freshly reports;
   disagreement, interaction without a report, selection, private field, unsafe characters or
   more than 2,000 characters to remove mean paste instead. An empty report beside typed text is
   no target (C4).
5. One method removes text: BackSpaces from the cursor back to the start of the matched run, a
   short wait, then commit of the run's replacement and what followed it. When the app showed
   no preview, the spoken `fix` words are in the box as ordinary text; the same run of BackSpaces
   also removes them (`len(removed) + len(tail)`), where the tail is the words taken off the end
   of the text before the cursor only if it ends with exactly the words Nerd-Dock committed.
   Any key, reset, focus change or click that moved things since means no removal: paste. It reports
   `UNTOUCHED`, `SENT` (never claimed as confirmed) or `UNCERTAIN` (interrupted; not committed).
6. It sits behind a code constant, turned on only once the owner accepted the residual risk,
   after a Switch re-review. The acceptance expires within 90 days. A wrong removal means off.
7. The last dictation's text is remembered apart from the per-field typed text, until Quit. It
   survives the engine restore, so `fix` works by paste after the hold ends, and it is never
   a deletion target. Private fields are never remembered.

### Consequences

- **Expected benefit:** voice correction with no extra keypress, no model, no text leaving the machine.
- **The smaller edit narrows the blast radius, not the exposure.** Fewer characters are at stake
  (back to the changed word, not the whole target), but every way the box can differ unnoticed is
  as likely as before, and a match early in the box deletes as much as before. The risk text below
  stays true as written.
- **New failure:** a near match can change a word the owner did not mean. It shows in Output text;
  pasting never touches the box.
- **Residual risk:** Nerd-Dock deletes by pressing BackSpace without being able to see your box
  for certain, so if something changed it unnoticed (mainly a mouse click, selection or paste, or
  the app rewriting it), it can delete text you did not mean to change. An app may also count or
  order those keys differently than expected and leave the text partly deleted or garbled; **Copy
  old text** is the only recovery Nerd-Dock offers. For 30 seconds after dictating, Nerd-Dock
  also receives every key you press, without logging or storing any. Because `fix` is a find and
  replace, a wrong near match can silently change words you did not mean to change; **Copy old
  text** is the recovery.
- **Costs:** the input method stays switched for up to 30 seconds; a `fix` spoken later is pasted;
  an app that resets the input method after every commit never lets `fix` replace in place;
  a removal in an app with no preview deletes the spoken words as well, so a miscount reaches the
  text before the match by that many characters more; text to remove that is multi-line
  or holds most emoji is paste only (text before the match no longer matters); hand edits are
  picked up only where the app reports its text; words of three letters or fewer, and case-only
  changes, are not fixed.

## ADR-0017: Rename Nerd-Dock to SaySo

*   **Status**: Accepted
*   **Deciders**: Owner
*   **Date**: 2026-12-09
*   **Related**: ADR-0001 to ADR-0016 (made under the old name)

**Context.** The app began as a front end to nerd-dictation. It no longer is one, and it
is to be published on PyPI for anyone, from <https://github.com/drusifer/sayso>. The
alternative was to keep the old name; no other candidate names are on record.

**Decision.** The name is SaySo: package and command `sayso`, application and D-Bus ID
`io.github.drusifer.SaySo`, settings in `~/.config/sayso`. Old settings are copied once
and left in place. `sayso setup` removes the old desktop files and shortcut so the two
apps do not coexist.

**Consequences.** Earlier records, including the ADRs above, keep the old name. GNOME may
ask again to approve the hold-to-talk shortcut, since the application ID is new.

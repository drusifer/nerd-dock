# Architecture Document: Fix command

*   **Status**: Amended 2026-12-09 twice. (1) The owner's request: `fix` is a local find and replace, with no cleanup model. (2) Phase 5, after the owner tried `fix` in a real app with no inline preview: the spoken words land in the box as ordinary text, so the replacer also removes them (sections 5.2, 5.3, 5.5), and the watch is 30 seconds, not 120. Switch re-check pending. Replacement stays off until Switch records the owner's acceptance (Owner Gate in `task.md`).
*   **Author**: Morpheus
*   **Last Updated**: 2026-12-09
*   **Scope**: Sprint 5 (STORY-NDOCK-15 to 18); ADR-0016

---

## 1. Summary

> "no - i want it to work like the prompt command - no prob that it has to wait til i stop taking to check for 'fix' at the front" (2026-12-08)

> "I'm not sure we need to go to the cleanup models for a fix ... it's always a find and replace operation." (2026-12-09)

Say `fix OLD to NEW` (or `with`) and stop. Nerd-Dock finds the words closest to OLD in the text
before the cursor, replaces that span with NEW and leaves everything else as it was. No model,
Jev, provider or `names.txt` is involved: nothing about a `fix` leaves the machine. The words
preview in the box as `prompt` does. Today the correction is delivered by paste. When replacement
is enabled, Nerd-Dock removes the text back to the changed word with forwarded **BackSpace**
keys and commits the rest. In an app with no preview the spoken words are already in the box
as ordinary text, so the same run of BackSpaces removes them too. Targets: T3 Code and other Electron apps, browsers, terminals.

**Residual risk (for the owner, verbatim; the wrong-near-match sentence was added in Task 4.3 at Switch's condition; "120" became "30" in Phase 5 at the owner's word)**

> Nerd-Dock deletes by pressing BackSpace without being able to see your box for certain, so if
> something changed it unnoticed (mainly a mouse click, selection or paste, or the app rewriting
> it), it can delete text you did not mean to change. An app may also count or order those keys
> differently than expected and leave the text partly deleted or garbled; **Copy old text** is
> the only recovery Nerd-Dock offers. For 30 seconds after dictating, Nerd-Dock also receives
> every key you press, without logging or storing any. Because `fix` is a find and replace, a
> wrong near match can silently change words you did not mean to change; **Copy old text** is
> the recovery.

Replacement ships **off** and the owner's acceptance of those three sentences turns it on.

Non-goals: undo, per-application settings, text after the cursor, accessibility readback, open
requests ("make the second sentence shorter"), more than one replacement per `fix`.

## 2. Why BackSpace

Path: app, Mutter, GNOME Shell, IBus, Nerd-Dock. Read from the installed Shell 51 `inputMethod.js`:

*   `delete_surrounding_text` is ignored for a client that reports no surrounding text (expected
    of terminals). Rejected: it fails one of the three targets.
*   `forward_key_event` is relayed to the focused client as a real key. All three targets accept
    BackSpace. **Not yet seen working here.**
*   Forwarded keys and committed text travel by different calls, so the commit could overtake the
    keys. Nerd-Dock waits (150 ms to start; the owner's try tunes it) before committing.
*   The terminal content purpose is relayed to the engine.

## 3. Keep the engine active after delivery

Today the previous input method is restored as soon as a dictation ends, so Nerd-Dock sees no
key, focus change or report between delivery and the next `fix`. Therefore, **only while the
replacement constant is on** (C2):

*   With **Cleanup** on, stay the active engine for **30 seconds** after a delivery (`box_memory.EXPIRY`,
    one constant for the hold and for how long typed text proves anything), passing all keys
    through. Then restore and forget that the box is known. Quit restores at once. The watch exists
    only to notice a key, click or paste between a dictation and its `fix`; the owner chose 30
    seconds after asking why it was 120 (2026-12-09). The clock restarts at every commit, so a long
    dictation is never cut short, and a `fix` spoken more than 30 seconds after the last words is
    pasted, not replaced.
*   `activate()` must not switch engines when ours is already active (a switch would look like a
    disable and lose the state).
*   C1: for those 30 seconds keys are only compared; keep no value, count or timing beyond the
    intact flag, and log nothing from a key press.

While the constant is off the engine is restored after each delivery, as today. That disable
forgets the field, so at the next `fix` there is normally no typed text: the target is a fresh
report, otherwise remembered text delivered by paste.

## 4. What gets fixed (the target)

`box_memory.py` holds, in memory only, **typed**: everything Nerd-Dock committed into this field,
and whether it is still **intact**.

*   Not intact after: a key press (lone modifiers and the talk shortcut excepted), focus-out,
    reset, disable, or 30 seconds. Focus-out, reset, disable and expiry also forget the field.
    The talk shortcut exemption covers `z` only with Super held (C3).
*   A **fresh report** is surrounding text received after the last delivery, key press and
    focus-out, with nothing selected. Only the part before the cursor counts, our preview words
    aside. Reports from terminal-purpose fields are ignored.

The target, read when the dictation ends:

| Fresh report | Typed and intact | Target |
|---|---|---|
| yes | yes | The longer of the two, if one ends with the other; otherwise none. An empty report means none (C4) |
| yes | no | The report (picks up hand edits and hand-typed text) |
| no | yes | Typed (the terminal case) |
| no | no | None |

An excerpt or single-paragraph report is safe by construction: what is removed is what was read,
immediately before the cursor. Compare with non-breaking spaces treated as spaces.

**When the spoken words are in the box** (the app showed no preview, or ended it, so
`token.landed` holds the words Nerd-Dock committed): the text before the cursor is the earlier
text **plus** those words, and Nerd-Dock knows both. `BoxMemory.source(spoken, landed)` then
reads the whole text before the cursor with nothing cut (`target("")`, the table above) and takes
the words off the end only if it **ends with `landed`** (compared with non-breaking spaces as
spaces; an exact suffix, not a search). `Source.text` is what comes before the words;
`Source.tail` is the box's own characters of the words (same length as `landed`). If the box
does not end with `landed`, because a key, a reset, a focus change or a click moved things after
the words began, there is no deletable source: `at_cursor` is False and the text is offered by
paste. The existing search for the spoken words (`_without`) must not apply here: it returns the
text unchanged when the words are not found, which would pass as "nothing was cut".
The case that matters most is a key pressed while speaking: it calls `disturbed()`, so only words
committed after it are typed text, `landed` is longer than they are, and the suffix test fails.
A fresh report answers the same question from the app's side.

**Remembered text** is separate from typed text. It is the last dictation's text, held in
`box_memory.py`, not tied to a field, and used only for paste, never as a deletion target:

*   Each dictation sets it to what went into the field (the inserted cleanup or answer, otherwise
    the words as dictated). A fix correction replaces it, so a second `fix` builds on the first.
*   A `fix` that changes nothing, an empty dictation or a private field leaves it unchanged.
*   It survives disable, engine restore, focus-out, reset and key presses. Quit clears it.

**None**, or an empty target: nothing is removed. If there is remembered text, it is the text to
search and the correction is offered by paste; otherwise the dictation is kept as it was said, with
"Nothing to fix". Neither case calls a model: **Cleanup** being on only enables the trigger (section 6).

## 5. Finding the words and replacing them

### 5.1 Matching (`fix_match.py`, standard library only)

`find_replace(target, old, new) -> Edit | None`, `Edit(start, end, new)`: replace
`target[start:end]` with `new`. Pure, deterministic, no I/O.

1. **Request.** `parse_request(description)` splits the words after `fix` at the first whole word
   `to` or `with` (any case, punctuation around it ignored) that follows at least one word. OLD is
   what precedes it, NEW everything after. No such word, an empty OLD or NEW, or OLD of more than
   three words: no request. NEW has its outer space and one trailing run of `. , ; : ! ?`
   removed (the recogniser punctuates the end of every utterance); it must hold a letter or digit.
2. **Words.** Split the target on whitespace (non-breaking spaces count). In each piece the
   word is the part from its first to its last letter or digit; a piece with none is skipped.
   The comparison key of a run is its words lowercased, with everything but letters and digits
   removed and the spaces closed up, so `E-mail` is `email` and `new york` is `newyork`.
3. **Candidates.** Every run of one to three consecutive words. Case, punctuation and where the
   recogniser put a space do not matter, because speech-to-text may not hear a word the same
   way twice. A run spans from its first word's first character to its last word's last
   character: punctuation around the run is kept.
4. **Score.** `difflib.SequenceMatcher(None, run_key, old_key).ratio()`, in that argument
   order; `real_quick_ratio` and `quick_ratio` skip hopeless runs first. A run is confident
   when the score is **at least 0.75** (exactly representable, so no rounding question) and,
   unless the keys are equal, **both keys have four or more characters**. In practice: equal,
   or one wrong letter, a plural or a transposition in a word of four or more letters
   (`smeshion` to `session` scores 0.80, `form` to `from` 0.75). Short words must be heard
   exactly; `teh`, `cat` and `cart` are never close enough.
5. **Choice.** Highest score; ties go to the run **ending nearest the end of the target**, then
   to the **shorter** run. An exact match therefore always beats a near one, and recently
   dictated text is preferred.
   **Same words (Neo's deviation, confirmed by Morpheus 2026-12-09):** when OLD and NEW hold the same
   words (case or punctuation only), every run that contains the exact words is skipped, not just
   the exact run, and the best of the remaining runs is replaced (none, for a case-only change). So
   `fix github to GitHub` leaves "use github" alone: "use github" scores 0.80 against `github` and
   would otherwise be replaced by `GitHub`, losing "use".
6. **OLD equals NEW** (same key, for example "fix session to session"): runs with an exact
   key (score 1.0) are excluded and the best of the rest above the threshold is replaced.
   Short keys have no near candidates, so they change nothing.
7. **Splice.** If the run's first character is a capital and NEW begins with a lowercase letter,
   NEW takes a capital (a word at a sentence start stays a capital). NEW is otherwise inserted
   as spoken. If the result equals the text already there, or the target is over 32,000
   characters: `None`.

`None` means nothing changed: the spoken words are kept as dictated, with "No match for that in
your box. Nothing changed." Remembered text and the clipboard are untouched.

Known limits, for the guide: only the first `to` or `with` splits ("fix go to the shop to
going" has OLD `go`); a case-only change ("fix github to GitHub") finds the same words and does
nothing; words of three letters or fewer must match exactly; a wrong near match is possible
and shows in **Output text** with the change marked, and pasting leaves the box alone.

### 5.2 Replacing (`field_replace.py`)

`field_replace.py` is still the only code that removes committed text. The edit is smaller
and so is the removal: BackSpace only back to the start of the matched run.

```python
replace_box(token, source: Source, edit: Edit,
            done: Callable[[Replacement], None]) -> None
```

*   removed = `source.text[edit.start:]`; typed = `edit.new + source.text[edit.end:]`.
    The text before `edit.start` is neither deleted nor retyped.
*   **Landed words (Phase 5):** when the spoken words are in the box as ordinary text, the run of
    BackSpaces is `len(removed) + len(source.tail)`: back over the spoken `fix` words, then over
    the tail from the match. Only `typed` is committed. The box then holds the earlier text, the
    corrected tail and nothing else, which is the same box as with a preview. With a preview
    `source.tail` is empty and nothing changes. One run, one wait, one commit: no second pass.
*   The refusals of section 5.3 now apply to `removed` (its length, 2,000) and to
    `removed + typed` (the one-BackSpace-per-character check). Multi-line text, emoji or
    anything unusual **before** the match no longer causes a refusal.

1. Check the refusals. Hide the preview if there is one (the `fix` words leave the box).
2. Forward `len(removed) + len(source.tail)` BackSpace press and release pairs.
3. Wait, without blocking GTK. Ignore resets and BackSpace echoes during this wait.
4. Commit `typed`. After `SENT`, the box memory's typed text is the full corrected text
   (`source.text[:edit.start] + typed`), as before, so a second `fix` reads the whole box.

`done` runs exactly once:

*   `UNTOUCHED`: no key sent. "Not replaced. Delete the old text, then paste."
*   `SENT`: keys and correction both sent. Nothing can confirm it, so never claim it did:
    "Fix sent to your box. Check it." **Copy old text** (the whole old target) is offered.
*   `UNCERTAIN`: another key, focus-out, disable, new dictation or Quit during the wait. Do not
    commit. Failure cue and notification (the success cue is for `SENT` only). "Your field may have changed. Check it: the old text may be gone." **Copy old text**
    and **Copy correction** stay.

This replaces SEC-011's confirm-or-disable rule (terminals can never confirm): Switch re-check.

### 5.3 Refuse to delete (paste instead)

When: replacement is off; the spoken words are neither a live preview nor exactly the words that
landed at the end of the box (reason `no_words`, or `mixed_words` if both are true, or
`no_engine` if the passage has no engine); the field is private; the state changed since
the target was read (key, focus-out, reset, another engine, or the box no longer ends with the
target); the app reports a selection, whether reported before or after the target was read
(BackSpace would remove the selection instead); the target may not end at the cursor (text was
stripped from it as the spoken command, SEC-012); the text to remove (`removed` plus the tail) is over 2,000
characters; or the text to remove, the tail or the text to retype holds anything that may not be one BackSpace per
character, or may run something (newline, tab, other control or format characters, combining
marks, characters above U+FFFF such as most emoji). Log the reason, never the text. Reasons are
distinct, so the owner's next try shows which guard stopped it: `off`, `no_box_text` (only
remembered text, nothing was read from the box), `target_not_at_cursor`, `no_words`,
`mixed_words`, `no_engine`, `private_field`, `state_changed`, `too_long`, `unsafe_characters`.
Landed words, guard by guard:

| Guard | In the landed case |
|---|---|
| Private field | Unchanged: the token or the live field is private, nothing is read or removed. |
| Focus | `focused(token.engine)` with `token.engine` not None; `still()` fails on any focus-out or reset since the read. |
| Key or reset disturbance | `disturbed()` clears typed text and the report, so the tail test in section 4 fails: paste. `memory.disturbed()` still runs before the BackSpaces (SEC-013). |
| SEC-012 (cut older text) | By construction: the tail is taken off the end by exact suffix, never searched for, so identical older text cannot be cut. `at_cursor` is True only then. |
| SEC-013 | Unchanged: `disturbed()` before the first BackSpace, so an abort leaves nothing remembered. |
| Safe characters | Applied to `removed + tail + typed`. |
| `MAX_TARGET_CHARS` | Applied to `len(removed) + len(tail)`. |
| `still()` | Compares `target()` with `source.text + source.tail`, so the box passes only if nothing moved since the read. |

### 5.4 What the smaller edit does to the deletion risk

It narrows the **blast radius**, not the **exposure**.

*   Narrowed: BackSpaces now run from the cursor back to the changed word, usually a few
    words to a sentence, not the whole target (up to 2,000 characters). If the box was
    changed unnoticed or an app miscounts keys, at most that many characters are wrong. The
    refusal limits cover only that stretch, so fewer fixes are refused.
*   Not narrowed: every way the box can differ unnoticed (click, selection, paste, app rewrite,
    an app that counts or orders keys differently) is as likely as before, and one wrong
    BackSpace is as wrong as before. When the match is early in the box the deletion is as
    large as before; the nearest-the-end rule only helps when the wanted word is recent.
*   Added by Phase 5: `len(tail)` more BackSpaces (the spoken `fix` words, typically 20 to 60
    characters) on the same exposure. No new class of failure, but a miscount now reaches the
    text before the match by that many characters more.
*   New: a near match can change a word the owner did not mean. That is visible in **Output
    text**, and pasting never touches the box; with replacement on, **Copy old text** recovers it.

The three sentences above therefore stay true as written and stay the condition for turning
replacement on. Switch re-checks the new arithmetic (`removed`, `typed`) and the unchanged mechanism.

### 5.5 What else can stop an in-place update in an app with no preview (read from the code, 2026-12-09)

The owner reported two things: `fix` "never is able to come back and update what was there", and
the spoken `fix` words are added to the box. Honest reading of the code:

1. **The first is expected today, and has a second cause.** `field_replace.ENABLED` is False, so no key
   is sent and the engine is not held (`holds_engine`), which is correct but means no `fix` can
   edit the box yet. With it on, the landed words would still have stopped it, in three places
   (each now in the Phase 5 change list): `_refusal` returns `no_preview` whenever `token.landed`;
   `BoxMemory.source()` sets `at_cursor` False, because typed text now holds the spoken words, so
   `target(spoken) != target("")`; and `still()` compares `target()` with `source.text`, which
   lacks the words. Fixing only the first would have moved the refusal, not removed it.
2. **Focus after the restore.** `focused(engine)` is `_active and NerdDockEngine.current is engine`.
   While held, `_active` stays True (`Dictation._needs_input_method` is true through
   `holding_engine`), so it holds. After the 30 seconds `restore()` sets `_active` False and the
   disable forgets the field: a later `fix` is pasted by design. `focused(None)` is also True when
   no engine has focus and the entry is active, so landed removal requires `token.engine` not
   None (refusal `no_engine`).
3. **The portal shortcut and the toggle key do not move focus** by anything in the code: the
   toggle is `gapplication action ... toggle` (an action, not `activate`), the portal path
   (`PortalShortcut`, `TalkMode`) only receives key events, and `do_activate`, the only
   `present()`, is not on either path. Clicking Nerd-Dock's own window button does take focus
   (the field's engine gets focus-out, `disturbed()`, no target), so that route is paste only.
   This was not observed, only read.
4. **The hold is gated three times, all by design:** `ENABLED`, **Cleanup** on (`holding_engine`
   needs `enabled`), and a delivery in the last 30 seconds (`delivered_recently`). Any one off
   means the engine is restored after the dictation and the next `fix` finds no typed text.
5. **An app that resets the input method after each commit** calls `do_reset`, which calls
   `disturbed()` after every chunk, so typed text never accumulates and every `fix` is pasted.
   This cannot be fixed here: refusals are logged with their reason (section 5.3) so the owner's
   try shows it.
6. **Keys forwarded by `forward_key_event` are not yet seen working** in any of the three kinds of
   app; the 150 ms wait is a guess.
7. **`activate()` while already ours** returns without switching (`elif current and self._active`);
   if something else changed the global engine meanwhile, ours was already disabled and the field
   forgotten, so that `fix` is pasted.

**Keys the owner presses while speaking, and the app's own handling, against the count.** A key
that may edit calls `disturbed()` (the talk shortcut, `z` with Super held, and lone modifiers
excepted), so typed text and the report are forgotten. Words spoken after it are typed text,
earlier words are not, and the exact-suffix test of section 4 fails: nothing is removed, the
words stay, and the status says so. A cursor move by key does the same (a report that ends before
the words, or no report, fails the test). A **mouse click** sends Nerd-Dock no key: where the app
reports its text the report no longer ends with the words and the test fails; where it does not
(terminals) nothing can show it, and it is the first sentence of the accepted risk. The count can
still be wrong if the app changes the words as it enters them (auto-capitalising, auto-correct,
smart quotes, emoji shortcuts), batches or collapses a commit (a terminal "pasted text" block),
or deletes by more than one character per BackSpace. A fresh report that disagrees with typed text
catches the first of these where the app reports; elsewhere it is the accepted risk.

**UNCERTAIN in the landed case** is the same as with a preview: another key, a focus change, a
disable, a new dictation or Quit after the first BackSpace and before the commit. The correction
is not committed. The box then lacks the old tail **and** the spoken words, both of which were
meant to go; the failure cue, "Your field may have changed. Check it: the old text may be gone.",
**Copy old text** (the earlier text, without the spoken words) and **Copy correction** stay.
`UNTOUCHED` keeps the words in the box, and the status says "Also delete the spoken words."

## 6. Components

| Component | Responsibility |
|---|---|
| `voice_command.py` | Modes, `parse_command()`, `trigger_state(partial)` for NDOCK-18. `validate_mode()` accepts only `CLEANUP` and `PROMPT`: a `fix` that reached a model would fail closed |
| `fix_match.py` (new) | `parse_request`, `find_replace`, `Edit`: section 5.1. No GTK, IBus or model |
| `box_memory.py` (new) | Typed text, intact state, report freshness, the target table (pure logic); `Source.tail` and the exact-suffix test for landed words; after `SENT`, prepends the untouched prefix to typed |
| `field_replace.py` (new) | Refusals and the BackSpace, wait, commit sequence over `removed`, the landed tail and `typed` |
| `fix_delivery.py` (new) | One outcome per `fix`, computed at once: no match, nothing to fix, correction pasted, `SENT`, `UNCERTAIN` |
| `ibus_engine.py` | Feed `box_memory` (commits, keys, focus, reset, reports, purpose) |
| `dictation.py` | Hold the engine after delivery |
| `cleanup_mode.py` | Trigger dispatch, private check, target read, `fix_match`, `fix_delivery`. A `fix` never reaches the worker, `Compare models`, **First** or **Best (Jev)** |
| `transcript_view.py`, `app.py`, `window.py` | Italics; clipboard, notify, copy buttons |

`fix_command.py` (model instructions, "unchanged" test, edge whitespace) is deleted. Edge
whitespace needs no code: the splice leaves every character outside the run alone.

**Does `fix` still need Cleanup on? Yes.** There is no technical need now; it is kept because it
is the simplest. The trigger (`parse_command`, italics, the 30-second hold) is already wired
behind the Cleanup switch and shared with `prompt`; removing the requirement means new dispatch
outside `CleanupMode`, and a hold that would put every user's keys in front of Nerd-Dock after
every dictation instead of only those who opted into Cleanup. A person with Cleanup off gets
ordinary text, as in the stories. Lifting it later is a separate, small decision (backlog).

**Security conditions:** H1 and H4 are retired with the model (no `rules.txt`, `names.txt`,
box text or description is sent anywhere; no model adds a newline). H2 (private fields: record, read,
match and replace nothing; clear on Quit), H3 (clipboard written only for a correction or an
owner click), H6 (while off, a test shows no key is forwarded; the switch is a code constant),
C1-C4 (sections 3 and 4) stay. New M1: the match is bounded by section 5.1 (threshold, 1 to 3
words, one replacement, 32,000-character cap) and a test pins the threshold, the tie rule and the
exact-wins rule. H5 was dropped with the isolated spike.

**Build-Environment Check:** new language, package manager, runtime or tool? **No** (`difflib`,
`re`, `unicodedata`).

## 7. Trying it in the real apps

Automated tests use the mocked engine. No agent probes the owner's apps.

1. NDOCK-16 ships: `fix OLD to NEW` works, delivered by paste. Replacement code is built, tested, off.
2. Switch re-reviews. The owner accepts the three sentences in section 1 (recorded, dated, expires
   within 90 days). Only then is the constant turned on.
3. The owner runs `make run` and, **with disposable text**, in T3 Code, their browser and their
   terminal (including an agent chat program if they use one): dictate, say `fix` with a
   misheard word near the end, then near the start; two dictations then `fix`; a 300-character
   box; `fix` after typing a correction by hand; `fix` after pressing Enter; `fix` after
   switching windows and back; `fix` after clicking elsewhere in the same text; Ctrl+V after a
   refused fix; a `fix` with no match.
4. The log names the refusal reason when it pastes. Any wrong removal turns the constant off.

Likely to show up: an app that resets the input method after each commit (every fix would paste);
a terminal program that shows a long commit as one "pasted text" block (BackSpace would remove
too much); the clipboard not settable while Nerd-Dock is unfocused (then a Copy button).

## 8. Order

(1) `voice_command.py` extraction on a green baseline (done); (2) remove the model-based fix
(section 9) and add `fix_match.py` test first; (3) NDOCK-16 on the new flow; (4) NDOCK-17, off,
on the tail edit; (5) gates and owner acceptance; (6) owner's try; (7) NDOCK-18 last; (8) Phase 5, the landed-words removal and the 30-second watch, then
Switch records the owner's acceptance and only then is the constant turned on (Owner Gate).

## 9. Delete list for @Neo (tree is uncommitted: delete by hand, then grep `FIX|fix_command|keep_edges|unchanged`)

**Source**

*   `nerd_dock/fix_command.py`: delete the file.
*   `nerd_dock/cleanup.py`: the `FIX_INSTRUCTIONS` and `FIX` imports; the `FIX` branch of
    `instructions()`; `_PROFILE_DESCRIPTIONS[FIX]`; the `FIX` branch of `request_text()` and its
    docstring line.
*   `nerd_dock/voice_command.py`: `FIX` leaves `_LABELS` and `_SENDS_CONTEXT`;
    `validate_mode()` accepts `CLEANUP` and `PROMPT` only. Keep `FIX`, `Mode`, `parse_command`,
    `trigger_state`.
*   `nerd_dock/jev_judge.py`: `FIX_QUESTION`, the `FIX` branch of `_question()`, the import.
*   `nerd_dock/model_race.py`: `_NO_ANSWER[FIX]` and the import.
*   `nerd_dock/comparison.py`: `_compared_with()`, the `FIX` import, and the `original`/`asked`
    plumbing it needed (the diff is against `text` again).
*   The adapters (`best_cleanup.py`, `first_cleanup.py`, `codex_server.py`, `tinker_cleanup.py`,
    `other_models.py`, `model_choice.py`) hold no fix-specific code: their diffs are the
    `voice_command` rename and `label()`. Keep them.
*   `nerd_dock/cleanup_mode.py`: the `_COPY[FIX]` block (working, unexpected, chosen); the `FIX`
    branches of `_model_context`, `choose()` (and its `SPOKEN_TOO` suffix), `_accept()`; `_pick_correction()`;
    the `keep_edges` and `unchanged` imports; `Session.chosen`'s use for `fix`. Rewrite
    `_prepare_fix()` as the flow of section 6: private check first, read the target, parse the
    request, `find_replace`, settle through `fix_delivery`; a `fix` that is not a request, has no
    target or no match keeps the words raw (the old "nothing to fix: clean it up as ordinary
    dictation" branch is gone; it still remembers the dictation for the no-target case).
*   `nerd_dock/fix_delivery.py`: `hold_back()`, the `value`/`error` parameters of `deliver()`,
    the `unchanged` and `keep_edges` use, `UNCHANGED` (becomes `NO_MATCH`), `TOO_LONG`.
    The `MAX_INPUT_CHARS` import goes with `hold_back()` (ruff F401); the 32,000 cap lives in
    `fix_match`. `deliver()` takes the `Edit` and builds the correction by splicing (until 4.2
    changes `replace_box` to take the `Edit`, it is passed the spliced whole text).
*   **Missed by the first list (found at the Phase 4 plan review):** in `cleanup_mode.py`,
    `NOTHING_TO_FIX` and `Session.note` with its two `session.note or` uses in `_apply()`
    (only the deleted "nothing to fix" branch ever set them; vulture flags the constant);
    the `_accept()` `FIX` branch is already listed, so `deliver()`'s old call site goes with it.
    `_prepare_fix()` always returns `False` (a `fix` never reaches `_COPY[FIX]`, which no
    longer exists, or the worker); every raw-words path calls `entry.invalidate_passage(token)`
    before returning, as `hold_back()` did. In `voice_command.py` update the `_SENDS_CONTEXT`
    comment. In `comparison.py` restore the old `(generation, group, text, validated, error, {})`
    tuple and `text` parameter names; keep the `model_context` lines (they serve `prompt`).
*   Kept on purpose (the grep for `FIX|unchanged` still finds them): `FIX`/`Mode`/`parse_command`
    in `voice_command.py`, `cleanup_mode.py` (`_remember_dictation`, `_prepare_command`),
    `window.py` (`COPY_LABEL[FIX]`); the word "unchanged" in `transcript_view.py`,
    `rules_file.py`, `box_memory.py`. `tests/test_comparison.py` has nothing to remove.
*   `nerd_dock/field_replace.py`, `nerd_dock/box_memory.py`: the section 5.2 changes.

**Tests** (failing test first for the new behaviour)

*   Delete `tests/test_fix_command.py`; add `tests/test_fix_match.py` (parse, threshold, short words,
    exact wins, tie goes to the end, OLD equals NEW, capital carried, trailing period dropped,
    already-NEW is no change, 32,000 cap).
*   `tests/test_fix_session.py`: drop the fake cleaner (`Run`), the model-failure, late-result,
    pending-discard, moved-on and owner-pick `fix` tests; keep and adapt paste, target,
    remembered text, private, quit and logging tests.
*   `tests/test_fix_uat.py`: keep `Desk` (the italics tests use it); "unchanged fix enters the
    words once" becomes "no match".
*   `tests/test_field_replace.py`: BackSpace count is `len(removed)`, only `typed` is committed,
    refusals look at `removed`, multi-line prefix allowed, typed is the full corrected text after `SENT`.
*   `tests/test_comparison.py`, `tests/test_voice_command.py` (`FIX` is not a valid model mode),
    `tests/test_cleanup_window.py`: remove only what mentions a model `fix`.

**Docs**

*   `docs/USER_GUIDE.md` Fix command section: replace "The model corrects the text"; "Wait for"
    step; the **What is sent**, **Compare models** and model-related **Memory** wording; the
    "Replacing in the box" text (deletion goes back to the changed word). Lines about `fix` in
    "Context from the text box", "Text handling" and the Gemini temporary-directory sentence.
*   `README.md`: the `fix` sentence and "cleanup and fix modes".
*   `docs/ARCH.md`: the `fix_command.py` row, the `fix_delivery.py` row, line ~118 and the
    "Fix command (ADR-0016)" section ("the model's `text`..."). @Oracle.

## 9b. Phase 5 change list for @Neo (test first, source and tests only; no constant change)

*   `nerd_dock/box_memory.py`: `EXPIRY = 30.0`. `Source.tail: str = ""`. `source(spoken, landed="")`:
    with `landed`, read `target("")` and, if it ends with `landed` (plain compare), return
    `Source(full[:-n], True, True, mark, full[-n:])`, else a paste-only source (`at_cursor` False)
    and never the `_without` path; with no `landed`, as now. `still()` compares `target()` with
    `source.text + source.tail`. An empty `text` after the tail means no target (remembered text).
*   `nerd_dock/field_replace.py`: replace `no_preview` with `no_words`, `mixed_words` and
    `no_engine` (section 5.3); `no_box_text` when `not source.from_box`; keep the order of the
    other guards. Preview case needs `valid and preedit_active and not landed and not tail`;
    landed case needs `landed and not preedit_active and tail and len(tail) == len(landed)` and
    `token.engine is not None`. BackSpace count `len(removed) + len(tail)`; limits and
    safe-character check as section 5.3. Update the module docstring (the 120 seconds, if named).
*   `nerd_dock/cleanup_mode.py` `_prepare_fix`: pass `landed` to `memory.source`. `ENABLED` untouched.
*   Tests: landed words removed with the tail (count is `len(removed) + len(tail)`, only `typed`
    committed, box memory equals the corrected text); a key between two spoken chunks, a reset, a
    focus change, a report that ends before the words, and a click-moved report each forward no
    key; identical older text is not cut (SEC-012); a refusal reason is logged for each guard and
    carries no text; `token.engine` None forwards no key; mixed words forward no key; the hold
    and `typed` expire at 30 seconds, not 29 (use `EXPIRY`, never a literal); the constant is off
    by default and no key is forwarded while off.
*   Docs: every "120 seconds" becomes "30 seconds" (the user guide, the stories, the backlog,
    ADR-0016, the Owner Gate statement; UAT rows keep the number they were run at until Trin re-runs
    them). The guide says that in an app with no preview the spoken words are removed too and what
    `UNTOUCHED` and `UNCERTAIN` leave behind.

## 10. Story changes (@Cypher)

NDOCK-16 is already rewritten. Remaining:

*   **16.5:** with no model, "nothing remembered" keeps the words raw (no cleanup pass).
*   **16.7, 16.8:** a bare `fix` and `fix` without `to` or `with` get their own short status, kept raw.
*   **Matching (16.6):** add the numbers of section 5.1 (0.75, four characters, three words, 32,000).
*   **17.1:** success is `SENT`: "Fix sent to your box. Check it." Removal runs back to the changed word only.
*   **17.2, 17.3, 17.4:** refusals are checked at replacement and cover the text removed or retyped.
*   **17.8:** the guide states the limits of section 5.1, plus multi-line, emoji, over 2,000 characters,
    hand edits in terminals, the 30 seconds, and the accepted risk.
*   **Open Question 2:** answered (section 6): Cleanup stays required.
*   **Open Question 1:** still open: does the owner accept the risk?

# Sprint 5 User Stories: Fix command

*   **Branch**: `main` (per `docs/SDLC.md`; commits, pushes, installs and releases remain the owner's decision)
*   **Source**: Owner's request, decision and follow-up feedback, 2026-12-08, quoted below
*   **Tier**: Tier 1 (Major). Nerd-Dock removes text from another application's field for the first time, including text it did not write, reversing the never-delete rule (ADR-0007, SEC-004) for this command. Needs Smith Gate 1, Morpheus architecture and ADR, Smith Gate 2 and Switch design gate.
*   **Status**: Amended 2026-12-09 for the owner's change: `fix` is a local find-and-replace, no cleanup model. Earlier: owner's 2026-12-08 answer (automatic, no extra key) per `ARCH_SPRINT5.md` section 9, and the Smith and Switch re-checks. `ARCH_SPRINT5.md` and the code still describe the model-based design until Morpheus and Neo update them.

> "A command editing the output after the cleanup has happened. Oftentimes, there's one or two words I need to correct. So maybe if I start an audio session with fix as the kind of first word, just like prompt, I will then describe what I want to be fixed. like "Fix smeshion to session""

> Asked about in-place editing, given that Nerd-Dock never deletes field text: "it should replace the entire cleanup text that's in the box that I'm editing in."

> "It's okay for the streaming text for a fix to display in the ouptute text area as long as it's removed once the fix is made. The fix will always be applied to the existing text in the entrybox."

> 2026-12-09: "I'm not sure we need to go to the cleanup models for a fix. Maybe it would work just as well if we just kept an index of all the words in the text that was in the box ... based on STT output without having to go to the models ... So it's always a find and replace operation." Owner agreed to `fix OLD to NEW`, close matching of OLD, nearest the end on ties, and no confident match meaning no change.

> "A really cool, nice to have feature would be if the text for prompt or a fix looked different in the output field as it was coming out, maybe with italics or something like that, or bold. If that's doable."

## Goal

> "no - i want it to work like the prompt command - no prob that it has to wait til i stop taking to check for 'fix' at the front"

The owner can correct a wrong word or two by voice: say `fix OLD to NEW` and stop. The corrected text replaces the text before the cursor in Electron apps (T3 Code), browsers and terminals. When Nerd-Dock cannot safely replace, it removes nothing and hands over the correction to paste. When no correction comes out, the spoken words are kept, so a message that merely starts with "Fix ..." is not lost.

## Assumptions made for the owner

1. **The target** is text immediately before the cursor, read from the app or typed by Nerd-Dock, including hand edits where the app reports them. Text after the cursor is not changed.
2. **Two sources,** read when the dictation ends. A *fresh report* is the app's text before the cursor, received after the last delivery, key press and focus change, with nothing selected; terminal reports are ignored. *Typed* text counts while *intact*: no key press (lone modifiers and the talk shortcut excepted), focus change, input-method reset or 30 seconds since. It is forgotten when the previous input method is restored (while replacement is off, after each delivery).
3. **Choosing:** with both, the longer if one ends with the other, otherwise none; with one, that one; with neither, none.
4. **Paste instead of deleting** when: replacement is off; no preview was possible; the field is private; the state changed since the target was read; the target is over 2,000 characters; or the target or correction holds a newline, tab, other control or format character, combining mark or character above U+FFFF (most emoji). The log gives the reason, never the text.
5. **Remembered text** is the last dictation's text (or the later correction), held in memory only until Quit, separate from typed text and any field. It is used only for a paste-only fix when there is no target, never to delete.
6. **A local find-and-replace does the correction**, with no model call. It uses an index of the words in the target, built from the box's text (text before the cursor when the app reports it, else the last dictation). Open requests such as "make the second sentence shorter" are no longer supported by `fix`; `prompt` is unaffected. **Compare models**, **First** and **Best (Jev)** do not apply to `fix`.
7. **Cleanup on only**, with the same first-word trigger rules as `prompt`. (Open question 2.)
8. **The spoken command is an instruction only when it produces a correction:** its words show live in **Output text** (and any live preview in the field, as today) and are then removed. With no correction, they are added to the field once as dictation. A bare `fix`, a `fix` with no separator or a `fix` with no confident match plays no cue.
9. **Nothing is sent to any provider for `fix`.** The box's text stays on the machine, and `names.txt` and `rules.txt` are not used.

---

## STORY-NDOCK-15: The owner tries replacement in real apps `@Switch`

**Dependency:** STORY-NDOCK-17 and the owner's recorded acceptance (see there).

**As the** owner,
**I want** to try `fix` in the apps I use,
**so that** I know it does not damage my writing.

### Acceptance Criteria

1. The owner runs `make run` and tries, with disposable text only, in T3 Code, their browser and their terminal (including an agent chat program if used). No agent probes the owner's apps. `@Switch`
2. In each: dictate then `fix`; two dictations then `fix`; a 300-character fix; `fix` after a hand correction, after pressing Enter, after switching windows and back, and after clicking elsewhere in the same text; Ctrl+V after a refused fix.
3. Any wrong removal turns replacement off. `@Switch`

---

## STORY-NDOCK-16: Say "fix ..." and get my box's text corrected

**As a** person who spots a wrong word in the box I am writing in,
**I want** to say `fix` and describe the change,
**so that** I get a corrected copy of my text without retyping or dictating it again.

Deliverable on its own: until STORY-NDOCK-17 is enabled, every correction is delivered by paste.

### Acceptance Criteria

1. Given **Cleanup** is on and there is a target (assumptions 1 to 3), when a completed dictation starts with the whole word `fix` (case-insensitive, leading whitespace and the same separator punctuation as `prompt` allowed) followed by `OLD to NEW` or `OLD with NEW`, the target is corrected locally, with no model call. OLD is the words before the first `to` or `with` that follows at least one word, and NEW is everything after it.
2. `fixed`, `fixes`, `fixing`, `fix-up`, `fix.py` and `fix` after the first word are ordinary dictation. With **Cleanup** off, `fix` is ordinary text and nothing is replaced.
3. Given the target contains "smeshion", when I say "Fix smeshion to session", that word becomes "session" and everything else, including line breaks, punctuation, capitals elsewhere and leading and trailing space, is exactly as it was. No trailing newline is added, and the spoken command is never part of the corrected text.
4. While I speak, the words show live in **Output text**. Once a correction is made, the spoken words are gone from **Output text**, which shows the corrected text with the change marked. There is no waiting status, since no model is called.
5. Given there is no target (or it is empty) and there is remembered text, the fix is applied to the remembered text and delivered as in criterion 9, except that the status and a notification say "Couldn't safely read your box. This fixes my last dictation: check before pasting." With nothing remembered, the dictation is kept as ordinary dictation, the status says "Nothing to fix", and no failure cue plays.
6. **Matching.** OLD is matched against every run of one to three consecutive words in the target, ignoring case and punctuation, because speech-to-text may not hear a misread word the same way twice. The closest run, if it is close enough to be confident, is replaced by NEW and nothing else changes. An exact match wins. If several runs match equally well, the one nearest the end of the target is used. If OLD comes out the same as NEW (for example "fix session to session"), the run most similar to NEW but not already NEW is replaced instead. The closeness threshold is Morpheus's to set and is recorded in `ARCH_SPRINT5.md`.
7. **Nothing changed.** Given no correction is produced (bare `fix`; no separator, as in "Fix the failing test"; empty OLD or NEW; no run close enough to OLD, or none to change when OLD equals NEW; or unconfirmed final words), nothing is changed. The spoken words, including `fix`, are added to the field once, as for ordinary dictation. The clipboard and remembered text are unchanged, and the status says "No match for that in your box. Nothing changed." for the no-match case, without the words. If I have typed, pressed Enter or left the field, nothing more is added to it.
8. Given a description that is not a find-and-replace (for example "Fix the failing test", dictated to a coding agent), criterion 7 applies and the words are kept.
9. Given a correction of a target is produced and not replaced in the field, the command words are not added, **Output text** shows the corrected text with the changed words marked, the corrected text is on the clipboard, and the window offers **Copy correction** (always, since the automatic clipboard write may fail) and **Copy what I said**, which copies the spoken words. The failure cue plays, never the success cue, and the status and a notification say "Not replaced. Delete the old text, then paste." This happens even if I have typed, pressed Enter or left the field. If the app had already put the command words in the box, the status also says to delete them. A new dictation or quitting while the fix is pending discards it instead.
10. Each `fix` reads its target afresh.
11. **No model.** `fix` calls no cleanup model, Jev or provider, so **Compare models**, **First** and **Best (Jev)** have no effect on it, and the window shows no model result boxes for it.
12. In a private or password field, nothing is read, replaced or remembered, and the last output is not used. The box's text and the spoken words are never logged or notified. `@Switch`

---

## STORY-NDOCK-17: The correction replaces the text in my box `@Switch`

**Dependency:** STORY-NDOCK-16 only. Built and tested switched off; enabled only after Switch re-review and the owner's recorded, dated acceptance (expiring within 90 days) of these three sentences:

> Nerd-Dock deletes by pressing BackSpace without being able to see your box for certain, so if something changed it unnoticed (mainly a mouse click, selection or paste, or the app rewriting it), it can delete text you did not mean to change. An app may also count or order those keys differently than expected and leave the text partly deleted or garbled; **Copy old text** is the only recovery Nerd-Dock offers. For 30 seconds after dictating, Nerd-Dock also receives every key you press, without logging or storing any.

**As a** person correcting the text I am writing,
**I want** the corrected text to take the place of what is in my box,
**so that** I can carry on or send it without selecting and pasting.

### Acceptance Criteria

1. Given replacement is enabled and no refusal applies, Nerd-Dock removes the target with BackSpace keys and commits the correction, without the command words. **Output text** shows the correction with the changes marked, the window offers **Copy what I said** and **Copy old text**, the success cue plays and the status says "Fix sent to your box. Check it." It never claims the field was replaced. `@Switch`
2. The refusals of assumption 4 are checked when the replacement happens, not only when the dictation ends. `@Switch`
3. Given any refusal applies, no key is sent and nothing is inserted, and STORY-NDOCK-16 criterion 9 applies. The notification contains none of the box's, dictated or corrected text. `@Switch`
4. Only text immediately before the cursor, read or typed, is ever removed. `@Switch`
5. Given another key, focus change, input-method disable, new dictation or Quit interrupts between removing and inserting, nothing is inserted. The failure cue plays, never the success cue, the status and a notification (containing none of the text) say "Your field may have changed. Check it: the old text may be gone.", and **Copy old text** and **Copy correction** stay available. `@Switch`
6. Given I start a new dictation or quit while a fix is pending and nothing has been removed, the late result changes neither field nor clipboard. `@Switch`
7. No other command or ordinary dictation ever removes committed text. `@Switch`
8. The user guide says how to say `fix OLD to NEW`, that it is a find-and-replace and what it changes, when it needs pasting, its limits (multi-line, emoji, over 2,000 characters, hand edits in terminals), that the input method stays on for 30 seconds after a delivery, that the success sound means "fix sent, check it" (Sounds table), that replacement is off until accepted, and the risk statement.
9. With replacement enabled and **Cleanup** on, `fix` works within 30 seconds of the last delivery with no extra key; later, only where the app reports its text. During those 30 seconds keys pass through and are never logged or stored; Quit restores the previous input method at once. `@Switch`

---

## STORY-NDOCK-18: See that a command is being heard (nice to have, lowest priority)

**Priority:** lowest; dropped first if it threatens STORY-NDOCK-15 to 17. **Dependency:** none for `prompt`; STORY-NDOCK-16 for `fix`.

**As a** person speaking a `prompt` or `fix`,
**I want** those words to look different in **Output text** as they arrive,
**so that** I can tell at once that Nerd-Dock heard a command and not ordinary dictation.

### Acceptance Criteria

1. Given **Cleanup** is on, when a dictation's first word is the `prompt` or `fix` trigger, its words show in italics in **Output text** as they stream, starting without waiting for the dictation to end.
2. Ordinary dictation, a trigger word later in a sentence, non-triggers such as `fixed` or `fix.py`, and dictation with **Cleanup** off look as they do today. A first word that turns out not to be a trigger loses the italics as soon as that is known.
3. The italics are gone once the result replaces the streamed words, and also when there is no result and the words are kept. The next dictation starts plain.
4. Only the **Output text** view is styled. The owner's entry box, its live preview and copied text are unchanged.

---

## Out of Scope
- Fixing a selection or a chosen part of the box, text after the cursor, or text in any other field.
- Multi-line replacement in the field.
- A spoken undo; replacing only the changed words inside the field; preserving rich formatting.
- Open `fix` requests such as "make the second sentence shorter", and any model call for `fix`.
- Replacing more than one match, or text spread over runs longer than three words.
- Reading the screen or using accessibility access to get text an app does not report.
- Remembering the last output across restarts.
- Other command words, or `fix` with **Cleanup** off.
- Styling anything in the owner's entry box.

## Open Questions
1. Does the owner accept the risk quoted in STORY-NDOCK-17? Owner answers. Until then every correction is pasted.
2. Should `fix` still require **Cleanup** on, now that it needs no model? Assumed yes, to keep the trigger rule the same as `prompt`; Morpheus or the owner may relax it.

Answered 2026-12-08: the owner runs the try; the apps that matter most are T3 Code and other Electron apps, browsers and terminals.

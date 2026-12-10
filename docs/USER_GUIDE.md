# SaySo user guide

## Server and key

SaySo has no server of its own: you need a Kyutai `moshi-server`. Enter its address and
API key under [Settings](#settings), or put them in `~/.config/sayso/stt.env` yourself
(keep it private: `chmod 600`):

```bash
STT_SERVER_URL=https://stt.example.org:8001
STT_API_KEY=your-key
```

The address starts with `http://` or `https://` and holds no user name or password. Over
`http://` neither the key nor your audio is encrypted, so use it only on a network you
trust. The file is read at each dictation, so a correction needs no restart. If either
line is missing, the window and a notification say which, and the mic stays off.

Only for an early private setup (otherwise ignore this), which keeps working: when `~/.config/pi-patch/stt.env`
exists, it gives the key and the server it always meant. That key is sent to no other
server.

## Start

```bash
sayso
```

`sayso` takes no options. It enters words through an IBus input method that it switches
on while you dictate and switches off afterwards. There is nothing to add in Settings.
Run `sayso setup` once after installing; see [Keyboard shortcut](#keyboard-shortcut).

## Using it

Click into a text field, press **Super+Z** and speak. Press **Super+Z** again to turn the mic
off; the last words arrive within a couple of seconds. If SaySo is not running, the first
press starts it in the background and turns the mic on.

| State | What it means |
|---|---|
| Mic on | The mic is open and connected to the server; words appear as you speak |
| Mic off | The mic is closed; the connection may still be delivering final words |

Only one speech connection runs at a time. If you start again before the previous
connection closes, the new start waits for it. Releasing the shortcut while waiting
cancels that start; wait for the opening click before speaking.

### Hold to talk

Turn on **Hold to talk** in the SaySo window. The mic is then open only while you hold
**Super+Z**. The choice is remembered. GNOME may ask once to approve the shortcut.
You can let go of Super or Z first. GNOME reports no release when Super comes up first,
so SaySo's input method also watches for Super or Z coming up while you dictate into
a text field. It compares releases with those keys only. While you dictate it also
checks whether a key press could have changed the box, which [`fix`](#fix-command)
needs. No key is recorded or logged.

That second signal needs a text field with the cursor in it. With none focused,
letting go of Super first can leave the mic on. To stop it, press **Super+Z** again
and let go of **Z** first, or open the window and click **Stop**.

While it is on, Super+Z cannot start SaySo, so SaySo starts by itself at login
(`~/.config/autostart/io.github.drusifer.SaySo.desktop`, removed when you switch back).
If it ends without quitting, Super+Z does nothing until you open it from Activities. Only
errors are notified.

SaySo stays running until you quit it. Open **SaySo** from Activities to see
the mic state and the **Hold to talk**, **Cleanup**, **Cleanup model** and **Compare
models** settings. Toggle mode has a **Start**/**Stop** button; hold mode uses the
shortcut, with **Stop** available while listening. **Quit** stays in the header bar.
Notifications report changes and errors.

### Output text

What you dictate also appears under **Output text**, below the settings, so you can
copy it even if no text field had the cursor. It is cleared every time you start
dictating, so it holds only the latest dictation. When cleanup or a prompt command
succeeds, it shows the cleaned text or prompt answer (starting at line 1); after a
[`fix`](#fix-command) it shows the correction. The box is
read-only: select part of it, or use the copy icon above it to copy it all. Nothing is
saved to disk. Words dictated into a password field are left out.

With **Cleanup** on, a dictation that starts with `prompt` or `fix` shows in italics
here while you speak and while the answer is on its way, so you can see the command was
heard. Only this view is styled: your text box and copied text are unchanged.

### Choosing the best version

Click the text in any comparison box, or in the change view, to use that version. It
replaces that passage in **Output text**, is copied to the clipboard, and the box you
picked gets a green outline. Paste it where you want it: picking a version never rewrites
text already in another app, and clicking over to SaySo leaves your original field
behind. Drag to select part of a box without choosing it. A model that answers after
you choose does not replace your choice.

### Software terms

Cleanup knows these are usually technical conversations: it writes "git push" for
"get push" and "JSON" for "jason", turns spoken symbols in commands into symbols ("dash dash help"),
and leaves a dictated command lower case with no final period. It happens only with
**Cleanup** on. For project names it still mishears, add them to
`~/.config/sayso/names.txt`, one per line.

### Settings

**Settings**, beside **Quit**, lets you see and edit:

- **Speech server**: the address and API key in use (the eye icon shows the key). They
  are saved to `~/.config/sayso/stt.env`; only what you change is written. A key taken
  from the early private setup is never copied there, so a new address needs its own key.
- **Models**: the model each provider is asked for. Empty a box to go back to the
  built-in one. Changes are saved to `~/.config/sayso/models.env`. A name the provider
  does not know shows up as a failed cleanup. Gemini's name ends in its thinking level,
  such as `-low`.
- **Cleanup instructions**, used by every cleanup model and by Jev (not by `prompt` or
  `fix`). Your edited copy is
  kept in `~/.config/sayso/rules.txt` and replaces the built-in instructions, so
  later built-in changes do not reach you until you choose **Restore built-in
  instructions** and save.
- **Names and terms** (`~/.config/sayso/names.txt`), one per line.

If the server is not set up, or the address in the file cannot be used, the bottom of the
window says so.

**Save** applies from the next dictation or request, with no restart. If any value is
refused, nothing is written. Closing the window discards your edits.

### When the speech server cannot be reached

The window never reads **Mic on** unless the server is receiving you. It shows
**Connecting…**, then **Not connected** in red, with a banner giving the server and the
reason, and a notification says the same even when the window is hidden. The banner
stays after you stop, until the next attempt. While the mic stays on, SaySo keeps
retrying and sends the last 5 seconds you spoke once it connects.

### Microphone level

While the mic is on, the bar under the status shows how loud you are: red **Too
quiet**, yellow **A bit quiet** or green **Good level**. It shows the microphone even
while the server is unreachable, so a moving bar means the mic works. It is empty while
the mic is off.

Above the bar is the name of the microphone selected in system sound settings, which
is the one SaySo records from. Change it there.

### Sounds

You can follow the status by ear, without looking away from the text field. These are
the desktop's own sounds:

| Sound | Meaning |
|---|---|
| Connected (`network-connectivity-established`) | Ready: speak now |
| Disconnected (`network-connectivity-lost`) | Mic off, and the final words have arrived |
| Volume change (`audio-volume-change`) | Cleanup improved the text. If nothing changed, the underline just disappears, silently. After a [`fix`](#replacing-in-the-box): the change was sent, check it |
| Attention (`window-attention`) | Something failed: mic did not open, connection failed or dropped (once per outage), released before ready, final words not confirmed, cleanup not applied, or a `fix` correction waiting for you to paste |

The app bundles no sounds; if a system file or `paplay` is missing, it stays silent. A
cue that fails to play, say while a headset changes modes, does not stop later ones.
Playback is asynchronous and uses the normal output volume; unavailable audio playback
does not interrupt dictation. Reconnection can produce a new open/close pair for the
new connection.

### Cleanup

Turn on **Cleanup** in the SaySo window to clean up what you dictated: it fixes
mishearings, spoken punctuation, filler and grammar while keeping your own wording. It
is off by default, remembers your choice, and
works independently of **Hold to talk**. A change applies to the next dictation;
the current passage keeps the setting it started with.

With Cleanup on, words appear in the focused text field as a **live inline preview**
while you speak. They are finalized as document text after cleanup. Turning the mic
off or releasing **Super+Z** closes the mic, receives the final words, then starts
cleanup. The window shows **Cleaning text…** while the model is working; the corrected
passage is inserted once when ready. Existing document text is never deleted to
make room for a rewrite. With Cleanup off, words are inserted immediately as before.
The window then reports **Cleanup applied.** or **No edits needed.** Skipped or
failed cleanup also sends a notification, including when the window is hidden.

You don't have to wait for cleanup. If you press Enter or type after releasing the mic,
or the app resets or leaves the field, nothing more is added to that field, including
final words still on their way. The cleanup still runs and its result goes to **Output
text**, quietly: no sound or notification, only the window's status line.

Stay in the original field if you want the cleanup put there. If you change the input context,
begin another dictation or quit, the owned preview is finalized as raw text instead
of applying a late correction. A service failure also preserves the raw passage
and shows a reason. If automatic delivery is unavailable, open the window to view
what changed. The cleaned text is in **Output text**; **Copy cleaned text** copies just
that passage for you to paste yourself. Cleanup never copies by itself (only a
[`fix`](#fix-command) correction does); raw words are not inserted twice.

Some applications cannot show an inline preview. They receive ordinary raw words
and use manual-copy recovery for the cleaned result. Support is not promised for
every editor, terminal or Electron application. Password/private input contexts
reported by IBus skip cleanup.

Native user navigation and focus changes were verified in GTK. An application
that moves its cursor programmatically may move its native composition instead
of cancelling it; SaySo cannot promise every such move cancels cleanup.
It still never deletes existing document text.

When cleanup changes your text, the window shows it inline: removed characters are
struck through on red and added characters are on green. It stays until the next
dictation and is never saved to disk.

#### Prompt command

With **Cleanup** on, starting a spoken passage with the standalone word `prompt` sends
the rest of what you said to the selected cleanup model(s) as a prompt to evaluate
instead of cleaning it as a transcript.

- **What triggers it:** A completed dictation beginning with `prompt` (any case,
  optional leading space) followed by space or separator punctuation (`,`, `:`, `.`,
  `;`, `-`, `—`) and non-empty prompt text — for example, `Prompt: list three HTTP
  status codes` or `prompt, write a two-line git commit message`. The leading `prompt`
  and its separator are stripped before sending.
- **What stays ordinary cleanup:** Hyphenated compounds (`prompt-based`,
  `prompt-engineering`), filenames (`prompt.py`), identifiers (`prompt_text`), words
  that only start with `prompt` (`promptly`, `prompting`, `prompted`, `prompts`), and
  `prompt` after the first word (`write a prompt for release notes`). When **Cleanup**
  is off, no model is called and passages starting with `prompt` commit as ordinary
  text.
- **Bare `prompt`:** Saying only `prompt` with no body (such as `prompt`, `Prompt.`, or
  `prompt:`) calls no model or Jev, keeps your original words once, and reports that no
  prompt text followed `'prompt'`.
- **What is sent — and why field text is excluded:**
  - **Existing text already in the focused field is never read or sent in prompt mode.**
    Unlike ordinary cleanup, prompt mode intentionally excludes surrounding field text
    so unrelated content in your editor, browser, or terminal cannot distract the
    answer or inject unintended instructions into your prompt (indirect prompt
    injection).
  - **Cleanup instructions (`rules.txt` and the built-in cleanup rubric) are not
    applied** in prompt mode so proofreading rules never cause models to refuse
    answering.
  - **`names.txt` (`~/.config/sayso/names.txt`) is still included** as a spelling
    reference for misheard proper nouns in your spoken prompt; an unreadable,
    non-UTF-8, or over-4,000-character `names.txt` stops prompt evaluation and keeps
    your original text with the reason.
  - Every prompt runs as a fresh, independent, single-turn evaluation with no
    conversation history across dictations and strictly no tool, file, shell, web, or
    MCP access. Switching Gemini between cleanup and prompt mode restarts its warm
    `agy` process cleanly so the two profiles never mix.
- **Delivery, reading, and recovery:** Live raw words still preview while you speak.
  After stopping, the window shows **Evaluating prompt…** and replaces the preview once
  with the direct answer (**Answer inserted.**). Answers appear as plain scrollable
  text in **Output text** (opening at line 1) with no red/green character diff. If
  automatic insertion is unavailable, the original words stay once, the answer is in
  **Output text**, and **Copy answer** copies it to the clipboard. If you moved on
  after stopping, the answer goes to **Output text** quietly. Password/private fields
  reported by IBus skip prompt commands without sending anything to models or putting
  text in **Output text**.
- **Terminal warning:** Prompt answers can span multiple lines (such as code or lists).
  Inserting a multi-line answer directly into a focused terminal emulator may execute
  lines immediately on newline. Avoid issuing prompt commands directly into an
  interactive shell prompt, or review and paste from **Output text** instead.
- **Multi-model and Compare models:** **First** races your checked models in parallel
  and inserts the first valid answer. **Best (Jev)** runs checked models and asks Jev
  which candidate best answers your prompt (without cleanup rules or field context;
  skips Jev if only one distinct answer returns; keeps original text if Jev fails or
  times out). With **Compare models** on, every checked model runs at most once and
  each box shows plain response text; click a box without dragging to copy its answer
  into **Output text** without overwriting your external field.

#### Fix command

With **Cleanup** on, start a passage with the word `fix` and say what to change as a
find and replace: `fix smeshion to session` (or `fix smeshion with session`).
SaySo finds the words in your box closest to `smeshion` and swaps them for
`session`, leaving everything else as it was. **No model is asked:** nothing you say or
have written leaves your computer for a `fix`. Where it safely can, it
[changes the text in your box](#replacing-in-the-box) by pressing BackSpace and typing
again; otherwise it hands you the result to paste.

To use it:

1. Turn on **Cleanup** and put the cursor at the end of the text you want to change.
2. Start dictating, say `fix`, the words to find, `to` (or `with`) and the new words,
   then stop. Leave the keyboard and mouse alone until it finishes.
3. If the window says **Fix sent to your box. Check it.**, read your box. **Copy old
   text** gets the old words back.
4. If it says **Not replaced. Delete the old text, then paste.**, delete the old text
   yourself and paste (**Ctrl+V**; most terminals use **Ctrl+Shift+V**).

- **What triggers it:** the same shapes as [`prompt`](#prompt-command): `fix` first,
  any case, then a space or separator punctuation. `fixed`, `fixes`, `fix-up`,
  `fix.py`, `fix_this` and `fix` later in a sentence stay ordinary dictation. With
  **Cleanup** off, `fix` is ordinary text and nothing is replaced: the command shares
  Cleanup's switch, though no cleanup runs.
- **How to say it:** the first `to` or `with` that follows a word splits what you said.
  The words before it (one to three) are what to find; everything after it, minus a
  final period, is what to put there. So `fix go to the shop to going` finds `go` and
  puts `the shop to going`. Only one replacement is made.
- **How the words are found:** your words are compared with every run of one to three
  words in the text, ignoring capitals, punctuation and where the speech recogniser put
  spaces (`new york`, `New York` and `newyork` are the same). An exact match wins.
  Otherwise a word of four or more letters with one wrong letter, a plural or two swapped
  letters is close enough (`smeshion` finds `session`); words of three letters or fewer
  must be heard exactly. If several runs match equally well, the one nearest the end
  of the text is used, the more recent words. A capital at the start of the old words
  is carried to the new ones.
- **Aim with a neighbour word:** to pick the right one of two similar words, say it with
  the word next to it: `fix the cat to the dog`, not `fix cat to dog`.
- **When nothing changes:** your spoken words are kept as you said them, with no cleanup,
  and the window says why:
  **No match for that in your box** (or the new words are already there),
  **Say 'fix OLD to NEW'** (no `to` or `with`, or nothing after it),
  **name at most three words to replace**,
  **only capitals or punctuation differ** (`fix github to GitHub` finds the same words
  and changes nothing), or **Nothing followed 'fix'** for a bare `fix`.
- **Risk of a wrong match:** a wrong near match can silently change words you did not
  mean to change; **Copy old text** is the recovery. SaySo shows the change marked.
  Check your box after a replacement, and check the marked change before you paste.
- **What gets fixed:** the text before the cursor, when the app reports it. Without a
  report (terminals give none that is used), the text SaySo itself entered there, if
  it is still your input method and nothing has disturbed it. It stays your input method
  for 30 seconds after entering text, so that text counts, in terminals too. After that,
  a `fix` in such an app works on your last dictation, to paste, and the message says
  **Couldn't safely read your box. This fixes my last dictation: check before pasting.**
  Text after the cursor is not considered, and text over 32,000 characters is not searched. With
  neither a readable box nor a last dictation, your words are kept as said and the
  window says **Nothing to fix**.
- **Getting a result to paste:** when nothing is replaced, the correction appears in **Output text**, the old words are
  struck through and the new ones highlighted in the change view (which scrolls to the
  first change), and the correction is put on the clipboard. The window and a
  notification say **Not replaced. Delete the old text, then paste.** The spoken
  command is not left in the box where there is an inline preview; in apps without an inline preview it already was,
  and the message adds **Also delete the spoken words.** You get the correction even
  if you typed or pressed Enter first. Starting another dictation drops it.
- **Buttons:** if paste gives you something else, click **Copy correction**. **Copy
  what I said** copies the command you spoke.
- **Memory:** your last dictation is held in memory, until Quit, so that `fix` has
  something to work on. A second `fix` builds on the first correction.
- **Models:** none. **Compare models**, **First** and **Best (Jev)** have no effect on a
  `fix`, and the window shows no model result boxes for it. Password and private
  fields are skipped: nothing is read, matched or remembered.
- **Clipboard and terminals:** a correction overwrites what was on your clipboard, and
  clipboard history or sync tools may keep it. A correction of several lines pasted
  into a terminal can run each line; check it first.

##### Replacing in the box

**This is on.** The project's author accepted this risk on 2026-12-09, until 2027-03-09. There is
no setting for it: turning it off takes a code change. It does not turn itself off, so
report any wrong removal.

> SaySo deletes by pressing BackSpace without being able to see your box for certain,
> so if something changed it unnoticed (mainly a mouse click, selection or paste, or the
> app rewriting it), it can delete text you did not mean to change. An app may also count
> or order those keys differently than expected and leave the text partly deleted or
> garbled; **Copy old text** is the only recovery SaySo offers. For 30 seconds after
> dictating, SaySo also receives every key you press, without logging or storing any.
> Because `fix` is a find and replace, a wrong near match can silently change words you
> did not mean to change; **Copy old text** is the recovery.

Try it first on text you can afford to lose. It works like this:

- **Held input method:** with **Cleanup** on, SaySo stays your input method for 30
  seconds after it enters text, so `fix` works in that time with no extra key. Later it
  works only where the app reports its text. Quit gives the input method back at once.
  Terminals are no exception: within that time, text SaySo typed there can be
  replaced in place.
- **Sent:** SaySo presses BackSpace from the cursor back to the changed words and
  types the new words and whatever followed them. If your app does not show words as you
  speak them, the `fix` words are already in the box, and the same BackSpaces remove them
  too; if you pressed a key, moved the cursor or clicked elsewhere since they were
  entered, nothing is removed and they stay for you to delete. Text before the changed words is
  neither removed nor retyped, so a longer or multi-line box is fine if the change is
  near the end. The window says **Fix sent to your box. Check it.** and offers **Copy old text**. The
  success sound means "sent, check it": SaySo cannot see what the app did. Your
  clipboard is left alone.
- **Interrupted:** if you press a key, leave the field, start dictating or quit between
  the removal and the new text, nothing more is typed. You get the failure sound and
  **Your field may have changed. Check it: the old text may be gone.**, with **Copy old
  text** and **Copy correction** (after Quit, only the notification).
- **Pasted instead,** with nothing removed: when the box could not be read for certain,
  the `fix` words already in the box (no inline preview) are no longer right before the
  cursor, the field is private, something changed meanwhile, the text from the changed
  words to the cursor (plus any `fix` words in the box) is over 2,000 characters, or that
  text or the new words hold more than one line, a tab, an invisible or combining
  character, or most emoji. Having no inline preview does not by itself mean paste.
  Terminals give no report that is used, so changes made there without a key press, such
  as a mouse paste, are not seen.

#### Choosing the model

**Cleanup model** selects Codex (default), Claude, Gemini, Inkling, **Best (Jev)** or
**First**. The choice is saved and applies from the next cleanup. A single model never
falls back to another when it fails or reaches its usage limit: switch by hand.

If the saved choice cannot be read, SaySo currently uses Codex without saying so.
Check **Cleanup model** if it matters which provider receives your text.

#### Setup and timing

You need only the sign-ins and keys for the models you use. SaySo installs no CLI
and does not reuse your STT key. The model names below are the built-in ones;
[Settings](#settings) shows and changes the ones in use.

| Model | What it needs | How it runs | Time limit |
|---|---|---|---|
| Codex | installed, signed-in `codex` CLI | background `codex app-server`, a fresh ephemeral thread per passage | 30 s |
| Claude | installed, signed-in `claude` CLI (Sonnet) | a new process per passage | 30 s |
| Gemini | installed, signed-in Antigravity CLI (`agy`) | background `agy` process, a fresh session per passage | 20 s |
| Inkling | `TINKER_API_KEY=...` in `~/.config/sayso/tinker.env` (mode 600), or that environment variable | `thinkingmachines/Inkling-2-Small` on Thinking Machines' Tinker | 30 s |

If the chosen model's CLI or key is missing, the window says **Cleanup model not set
up**. A CLI that is installed but not signed in is found only when a cleanup fails.

A single-model cleanup runs one request at a time, with only the latest completed
passage allowed to wait. The mic can reopen while a previous request finishes; its
older result cannot change the new passage. Passages longer than 32,000 characters
skip cleanup.

Short probes on 2026-12-04 took about 3 to 6 seconds for Inkling, mostly model
reasoning.

**Gemini details.** SaySo uses **`agy` 1.5.22** with the
**`gemini-4-hydrogen-low`** model, searching the process PATH and then
`~/.local/bin/agy`. With Cleanup on and Gemini in use, a background process is prepared
in advance; every passage uses a fresh conversation session, so earlier dictation is
not continued into the next request. One short production probe took 2.54 seconds with
startup and 1.74 seconds with the process already warm; these are samples, not
guaranteed response times. The observed process used about 255 MiB of resident memory.
It is recycled after 32 sessions and stopped on Quit.

#### Best (Jev)

Choose **Best (Jev)** under **Cleanup model** to run the checked models on the same
passage and have TypeSafe's Jev decision model pick the cleanup that is used. Put
`TYPESAFE_API_KEY=...` in `~/.config/sayso/typesafe.env` (mode 600), or set that
environment variable.

- With **Compare models** on, each model's box shows Jev's score (its probability of
  being the best answer), and the picked box is outlined and marked with a gold star.
  Models that gave the same answer share one score.
- The status line names the pick and the time the Jev step added, such as
  `adding 0.26s`. That time does not include waiting for the models. The line is not
  shown when the cleaned text is only offered for copying.
- If Jev fails or takes over 5 seconds, your original text is kept and the window says
  why. No other answer is substituted; you can still copy one from its box.
- If only one distinct answer comes back, it is used and the window says Jev was not
  asked. No score is shown.
- It waits for every checked model. From 15 seconds after the start it stops waiting as
  soon as one good answer is in; with none, it waits up to 40 seconds. A model left
  behind is not cancelled. Jev's step comes on top.
- Your transcript, names list and (in cleanup mode only — never in prompt mode) field
  context go to every checked model provider. TypeSafe receives those and the candidate
  answers. Jev is not told which model wrote which answer.

#### First

Choose **First** under **Cleanup model** to run the checked models together and use
whichever good cleanup comes back first. Failed answers are skipped. Jev is not used.

- The status line names the winner and its time. With **Compare models** on, its box
  is outlined and starred, and the other boxes fill in as their answers arrive.
- The other models still run to the end, so each passage counts against every checked
  model's plan. Your transcript, names list and (in cleanup mode only — never in prompt
  mode) field context go to all of their providers.
- With no good answer within 40 seconds, your original text is kept.

#### What cleanup changes

Cleanup aims at an accurate record of what you said, not a rewrite. The models and
Jev follow the same ranked list, in `sayso/rubric.py`:

1. Keep your meaning, wording, word order and hedges.
2. Fix misheard words, listed names and spoken punctuation.
3. Remove filler, repetition and false starts.
4. Fix grammar, capitalization and punctuation, with no other rewriting.

The list ends with paired GOOD and BAD examples. To change a behavior, add or edit a
pair there, then run `make run` from a source checkout, which reinstalls and restarts SaySo.
Without a checkout, change the rules in [Settings](#settings).

#### Names and terms

Speech recognition often mishears proper nouns. List the ones you use in
`~/.config/sayso/names.txt`, one per line; `#` starts a comment. A line can say
what it is often heard as, such as `Jev (often heard as Kev)`.

Every cleanup model, and Jev, receives the list with each request, so it also reaches
their providers. Edits apply to the next dictation. It helps only with **Cleanup** on,
and a model can still miss a name.

With no file, a built-in list is used (SaySo and the model names); save your own to replace it. A file that is there but cannot be sent whole stops cleanup:
your original text is kept and the window and a notification say why. That happens when
the file is over 4,000 characters (comments count), is not UTF-8 text or cannot be
read. Nothing is cut short or silently left out.

#### Spoken punctuation

With **Cleanup** on, you can say punctuation and symbols by name, such as "question
mark", "new line", "hash mark" or "slash": "slash sprint" becomes `/sprint`. A model
decides from the sentence whether you meant the symbol or the word, so it can
occasionally get it wrong. The live preview still shows the words you said.

#### Context from the text box

Ordinary cleanup also receives the text already in the box, up to 8,000 characters
around the cursor, as reference only: cleanup never rewrites it. This works only in apps
that report their text to the input method, and never in private fields. **Prompt
commands never read or send text from the focused box** (see
[Prompt command](#prompt-command)). A [`fix`](#fix-command) reads the box on your
computer only and sends nothing.

#### Compare models

With **Cleanup** and **Compare models** on, the same dictation, names list and (in
cleanup mode only — never in prompt mode) field context are also sent to the other
checked models (Gemini, Claude and Codex through your signed-in CLIs, and Inkling
through your Tinker key). The chosen model's answer is the
one put in the field, and its box comes first. With **Best (Jev)** or **First** the
boxes show the answers that choice collected; no model is called twice. The window
grows wider and shows each model's time and changes side by side, two to a row, next
to the controls; each panel scrolls on its own. Codex, Gemini and Inkling keep a
process or client ready while Claude starts a process per passage, which affects the
times. This counts against those plans, and their data settings apply. No model is
given tools. Off by default.

Every model has a box as soon as comparison is on. Uncheck a box to stop using that
model, for example when it is out of tokens; check it again later. This is saved and
also applies to **Best (Jev)** and **First**. A single model chosen under **Cleanup
model** always runs, so its checkbox is locked.

If the saved checkboxes (`~/.config/sayso/models-off`) cannot be read, no model is
treated as checked, because any of them may have been one you unchecked. The status
line says so and you get one notification. A single chosen model still runs; **Best
(Jev)** and **First** keep your original text until you check a box. Boxes you check
then last only until Quit; fix or delete the file and restart SaySo. If a change
cannot be saved, the status line says that it ends at Quit.

**Copy cleaned text** under the change view, and the copy icon on each comparison
panel, put that cleaned text on the clipboard with one click.

#### Text handling

Enabling Cleanup sends the completed transcript, any text box context (never in prompt
mode) and your names list to the model providers
in use: the
selected model; every checked model with **Best (Jev)**, **First** or **Compare
models**; and, with **Best (Jev)**, TypeSafe, which also receives the candidate
answers. Models are reached through your own CLI sign-in or API key. Jev requests
always go to `https://api.typesafe.ai`; `TYPESAFE_BASE_URL` is ignored and the TypeSafe
library's debug request logging is kept off.

SaySo keeps pending and recovery text in memory, clears it on quit, and does not
write transcript history or include transcripts, prompts or answers in logs or
notifications. Diagnostics record phases, mode (`cleanup`, `prompt` or `fix`), model names,
character counts, durations, Jev's winning probability, error types and static skip or
context-change reasons.

Codex threads are requested as ephemeral and Claude runs without session persistence.
Gemini's CLI can create temporary session records in a private mode-0700
`~/.gemini/sayso-cleanup-*` directory for cleanup and prompt passages. Those
records may remain while the process is warm. Switching between those modes, recycling
or Quit removes only that owned directory, best effort; crashes or failed requests can
leave it behind.
Your other conversations, global history and settings are not cleared. Fresh sessions
isolate passages; they are not a promise that a CLI never writes records. Retention by
any provider is outside SaySo's control.

### Refreshing the app and quitting

From a source checkout, `make run` gracefully stops the current background instance, waits for it to exit,
installs current source and opens a fresh window. This also restores and rebinds
the hold-to-talk shortcut in the right order. If the old instance cannot stop,
the command fails before reinstalling instead of showing a stale window.

**Quit** and the title-bar **X** do the same thing: close the window, stop microphone
capture and the model processes, release the shortcut and exit. Minimize the window to
keep dictating with it out of the way. After quitting, Super+Z starts SaySo again;
in hold mode the key goes back to its toggle behavior until the app is running.

## Keyboard shortcut

`sayso setup` installs the desktop entry, icon and D-Bus service (which lets the shortcut
start SaySo) for the installed command, and binds **Super+Z**. It prints each file it
writes. Any other custom shortcut on Super+Z is removed; its name and command are printed
first. Run it again if the `sayso` command moves. `make install` runs it for you, and
`make install-shortcut` only binds the key. The shortcut runs:

```bash
gapplication action io.github.drusifer.SaySo toggle
```

In hold-to-talk mode SaySo takes the key from this shortcut and binds it through the
desktop's GlobalShortcuts portal, which reports the release (with the exception described
under [Hold to talk](#hold-to-talk)). It gives the key back on Quit.

## Upgrading from Nerd-Dock

SaySo is the new name of Nerd-Dock. Quit Nerd-Dock, install SaySo, then:

```bash
sayso setup
pipx uninstall nerd-dock
```

- `sayso setup` removes the Nerd-Dock desktop entry, icon and D-Bus service, and moves
  Super+Z from the Nerd-Dock command to SaySo.
- The first time SaySo starts it copies `~/.config/nerd-dock` to `~/.config/sayso`,
  keeping file permissions. The old folder is not changed; delete it when you like.
  Edit the files under `~/.config/sayso` from now on.
- If you used **Hold to talk**, also delete
  `~/.config/autostart/io.github.drusifer.NerdDock.desktop`.

## Troubleshooting

- "Speech server not set up", or "The saved server address cannot be used": see
  [Server and key](#server-and-key).
- "rejected the API key": the key does not match the server's.
- Listening but no words: check the server is reachable and look at the log. A lost connection is retried with a growing delay.
- Words recognised but nothing appears: click into the text field first. IBus must be running
  (it is by default on GNOME).
- Typing in another layout or language stops working after SaySo crashed: press Super+Space.
- **Cleanup model not set up**: sign in to the chosen model's CLI or add its key (see
  [Setup and timing](#setup-and-timing)), then choose it or enable **Cleanup** again.
  **Best (Jev)** also needs `TYPESAFE_API_KEY`. With **Best (Jev)** or **First**, this
  also appears when no model is checked.
- A model or service error leaves the original words untouched; check its sign-in, key
  or usage limit.
- **Every model is unchecked or not set up**: turn on **Compare models** and check a
  box, or choose a single model.
- A message about `names.txt` or `models-off`: fix the file named, as described under
  [Names and terms](#names-and-terms) and [Compare models](#compare-models).
- Mic stays on after letting go in hold mode: press **Super+Z** again and let go of
  **Z** first, or click **Stop** in the window.
- Paste after a `fix` gives your old clipboard: open SaySo and click **Copy
  correction**.
- The raw passage stayed instead of the cleaned result or prompt answer: open SaySo
  for **Copy cleaned text** (or **Copy answer**); the field may lack inline-preview
  support or the input context changed during processing.

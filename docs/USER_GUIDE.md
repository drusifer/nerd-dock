# Nerd-Dock user guide

## Start

```bash
nerd-dock
```

It takes no options. It connects to `http://superman.lan:8001`, reads the key from the
`STT_API_KEY=...` line in `~/.config/pi-patch/stt.env`, and enters words through an IBus input method that it switches on while you dictate and
switches off afterwards. There is nothing to add in Settings.

## Using it

Click into a text field, press **Super+Z** and speak. Press **Super+Z** again to turn the mic
off; the last words arrive within a couple of seconds. If Nerd-Dock is not running, the first
press starts it in the background and turns the mic on.

| State | What it means |
|---|---|
| Mic on | The mic is open and connected to the server; words appear as you speak |
| Mic off | The mic is closed; the connection may still be delivering final words |

Only one speech connection runs at a time. If you start again before the previous
connection closes, the new start waits for it. Releasing the shortcut while waiting
cancels that start; wait for the opening click before speaking.

### Hold to talk

Turn on **Hold to talk** in the Nerd-Dock window. The mic is then open only while you hold
**Super+Z**. The choice is remembered. GNOME may ask once to approve the shortcut.

While it is on, Super+Z cannot start Nerd-Dock, so Nerd-Dock starts by itself at login
(`~/.config/autostart/io.github.drusifer.NerdDock.desktop`, removed when you switch back).
If it ends without quitting, Super+Z does nothing until you open it from Activities. Only
errors are notified.

Nerd-Dock stays running until you quit it. Open **Nerd-Dock** from Activities to see
the mic state and the **Hold to talk** and **Cleanup** settings. Toggle mode has a
**Start**/**Stop** button; hold mode uses the shortcut, with **Stop** available while
listening. **Quit** stays in the header bar. Notifications report changes and errors.

### Cleanup

Turn on **Cleanup** in the Nerd-Dock window to add professional polish after
dictation: correct grammar, improve clarity and flow, remove filler and repetition,
and add paragraph breaks or simple lists where helpful while preserving your meaning
and facts. It is off by default, remembers your choice, and
works independently of **Hold to talk**. A change applies to the next dictation;
the current passage keeps the setting it started with.

With Cleanup on, words appear in the focused text field as a **live inline preview**
while you speak. They are finalized as document text after cleanup. Turning the mic
off or releasing **Super+Z** closes the mic, receives the final words, then starts
cleanup. The window shows **Cleaning text…** while Gemini is working; the corrected
passage is inserted once when ready. Existing document text is never deleted to
make room for a rewrite. With Cleanup off, words are inserted immediately as before.
The window then reports **Cleanup applied.** or **No edits needed.** Skipped or
failed cleanup also sends a notification, including when the window is hidden.

You don't have to wait for cleanup. If you press Enter or type after releasing the mic,
or the app resets or leaves the field, the cleanup is dropped silently and nothing more
is added, including final words still on their way.

Stay in the original field if you want the cleanup. If you change the input context,
begin another dictation or quit, the owned preview is finalized as raw text instead
of applying a late correction. A service failure also preserves the raw passage
and shows a reason. If automatic delivery is unavailable, open the window to view
what changed, then choose **Copy cleaned text** to paste it
yourself. Copying never happens automatically; raw words are not inserted twice.

Some applications cannot show an inline preview. They receive ordinary raw words
and use manual-copy recovery for the cleaned result. Support is not promised for
every editor, terminal or Electron application. Password/private input contexts
reported by IBus skip cleanup.

Native user navigation and focus changes were verified in GTK. An application
that moves its cursor programmatically may move its native composition instead
of cancelling it; Nerd-Dock cannot promise every such move cancels cleanup.
It still never deletes existing document text.

#### Sentence by sentence

Off by default. With it on, each finished sentence goes to the selected model while
you are still speaking, so only the last part is left when you stop. The text field
still changes once, at the end. Very short sentences travel with the next one.

Trade-offs: the model cannot fix a false start that you correct in a later
sentence, paragraphs and lists are weaker, and each dictation makes several
requests. Sentences already sent stay sent even if you then move on. Private fields
send nothing. If any one request fails, the whole original is kept. With
**Compare models** on, the other models still clean the whole passage after you
stop, so you can compare quality; the selected model's time is only the wait after
stopping.

#### Setup and timing

Codex, Claude and Gemini each need their own installed, signed-in CLI (`codex`,
`claude` or `agy`).

**Inkling** (`thinkingmachines/Inkling-2-Small` on Thinking Machines' Tinker) needs
no CLI. Put `TINKER_API_KEY=...` in `~/.config/nerd-dock/tinker.env` (mode 600), or
set that environment variable. Selecting it sends the transcript and any field
context to Tinker; so does **Compare models**, even when another model is selected.
Short probes on 2026-12-04 took about 3 to 6 seconds, mostly model reasoning.

The rest of this section describes Gemini, which uses **Antigravity CLI (`agy` 1.5.22)**.
Authenticate using `agy` before enabling Cleanup. Nerd-Dock searches the process
PATH and then `~/.local/bin/agy`; it does not install the CLI or reuse your STT key.
If the CLI is missing, Cleanup stays off and the window explains what is needed.

The selected model is **`gemini-4-hydrogen-low`**. Enabling Cleanup prepares a
background `agy` process; a saved-on preference prepares it when Nerd-Dock starts.
Every passage uses a fresh conversation session, so earlier dictation is not
continued into the next request. Session closing and preparation happen in the
background after delivering a result.

One short production probe took 2.54 seconds with startup and 1.74 seconds with the
same process already warm. These are samples, not guaranteed response times.
The observed background process used about 255 MiB of resident memory. Cleanup has
a 20-second request deadline including any wait for background preparation. One
request runs at a time, with only the latest completed passage allowed to wait.
The mic can reopen while a previous request finishes; its older result cannot
change the new passage. Passages longer than 32,000 characters skip cleanup.

The process is recycled after 32 sessions and stopped on Quit. It is not kept warm
until Cleanup has been enabled; turning the preference off prevents cleanup for
new passages, while the existing process can remain warm until Quit or recycling.

When cleanup changes your text, the window shows it inline: removed characters are
struck through on red and added characters are on green. It stays until the next
dictation and is never saved to disk.

#### Choosing the model

**Cleanup model** selects Codex (default), Claude or Gemini, using that command-line
tool's own sign-in. Switch when one reaches its usage limit; there is no automatic
fallback. The choice is saved and applies from the next cleanup.

#### Context from the text box

Cleanup also receives the text already in the box, up to 8,000 characters around the
cursor, as reference only: it is never rewritten. This works only in apps that report
their text to the input method, and never in private fields.

#### Compare models

With **Cleanup** and **Compare models** on, the same dictation and context are also
sent to the other models (Gemini, Claude and Codex through your signed-in CLIs, and
Inkling through your Tinker key). The selected model fills the box. The window grows
wider and shows each model's time and changes side by side, two to a row, next to
the controls; each panel scrolls on its own.
Gemini and Codex are kept running while Claude starts per passage, which affects
the times. This counts against those plans, and their
data settings apply. Both run with tools turned off. Off by default.

**Copy cleaned text** under the change view, and the copy icon on each comparison
panel, put that cleaned text on the clipboard with one click.

#### Microphone level

While the mic is on, the bar under the status shows how loud you are: red **Too
quiet**, yellow **A bit quiet** or green **Good level**. It reads only the audio
being dictated, so it is empty while the mic is off.

Above the bar is the name of the microphone selected in system sound settings, which
is the one Nerd-Dock records from. Change it there.

#### Sounds

You can follow the status by ear, without looking away from the text field. These are
the desktop's own sounds:

| Sound | Meaning |
|---|---|
| Connected (`network-connectivity-established`) | Ready: speak now |
| Disconnected (`network-connectivity-lost`) | Mic off, and the final words have arrived |
| Volume change (`audio-volume-change`) | Cleanup improved the text. If nothing changed, the underline just disappears, silently |
| Attention (`window-attention`) | Something failed: mic did not open, connection failed or dropped (once per outage), released before ready, final words not confirmed, or cleanup not applied |

The app bundles no sounds; if a system file or `paplay` is missing, it stays silent.
Playback is asynchronous and uses the normal output volume; unavailable audio playback does not interrupt
dictation. Reconnection can produce a new open/close pair for the new connection.

#### Text handling

Enabling Cleanup sends the completed transcript, and any text box context, to the
**selected model through your own CLI account**. Nerd-Dock keeps pending/recovery text in memory, clears it on quit, and
does not write transcript history or include transcripts in logs or notifications.
Diagnostics record only cleanup phases, character counts, durations and static
skip/context-change reasons to distinguish a model failure from a delivery failure.

The background CLI can create temporary session records in a private mode-0700
`~/.gemini/nerd-dock-cleanup-*` directory. Those records may remain while the
process is warm. Recycling or Quit removes only that owned directory, best
effort; crashes or failed cleanup can leave it behind. Your other conversations,
global history and settings are not cleared. Fresh sessions isolate passages;
they are not a promise that the CLI never writes temporary records. Google
service-side retention remains outside Nerd-Dock's control.

**Build status, 2026-12-02:** Cleanup passed tests, code/security review and actual
GTK preview/model/failure/focus checks. The follow-up launch/quit fix was installed
and checked through `make run`; the updated installed window exposes Cleanup.
No version bump, commit or push was performed by the agent.

### Refreshing the app and quitting

`make run` gracefully stops the current background instance, waits for it to exit,
installs current source and opens a fresh window. This also restores and rebinds
the hold-to-talk shortcut in the right order. If the old instance cannot stop,
the command fails before reinstalling instead of showing a stale window.

**Quit** and the title-bar **X** do the same thing: close the window, stop microphone
capture and the model processes, release the shortcut and exit. Minimize the window to
keep dictating with it out of the way. After quitting, Super+Z starts Nerd-Dock again;
in hold mode the key goes back to its toggle behavior until the app is running.

## Keyboard shortcut

`make install` binds **Super+Z** (`make install-shortcut` does only that). Any other custom
shortcut on Super+Z is removed; its name and command are printed first. The shortcut runs:

```bash
gapplication action io.github.drusifer.NerdDock toggle
```

In hold-to-talk mode Nerd-Dock takes the key from this shortcut and binds it through the
desktop's GlobalShortcuts portal, which reports the release. It gives the key back on Quit.

## Troubleshooting

- "rejected the API key": the key does not match the server's.
- Listening but no words: check the server is reachable and look at the log. A lost connection is retried with a growing delay.
- Words recognised but nothing appears: click into the text field first. IBus must be running
  (it is by default on GNOME).
- Typing in another layout or language stops working after Nerd-Dock crashed: press Super+Space.
- Cleanup unavailable: confirm `agy` is installed and signed in, then enable
  **Cleanup** again. A service/model access error leaves the original words untouched.
- The raw passage stayed instead of the cleaned result: open Nerd-Dock for
  **Copy cleaned text**; the field may lack inline-preview support or the input
  context changed during processing.

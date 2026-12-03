# Finding: Live cleanup uses engine-owned inline composition

- **Type:** Spike / implementation acceptance
- **Date / author:** 2026-12-02 / Neo input-rewrite subagent
- **Status:** Complete — native preedit selected; cached document deletion removed
- **Related work:** STORY-NDOCK-9, ADR-0007, SEC-004

## Question and Context

Can words remain visible while speaking, then become grammatically corrected text
without deleting the wrong part of another application's document?

The original committed-text replacement experiment proved native IBus mutation
works, but exposed stale client cursor/surrounding-text caches. That approach was
rejected before delivery. The final design owns its visible inline composition
through native IBus preedit, then commits either corrected text or raw text.

## Method and Evidence

### Rejected committed-span approach

The IBus native API exposes surrounding text and character-relative deletion.
Fourteen initial safety tests covered exact acknowledged spans and invalidation.
An isolated real Gtk.Entry experiment plus actual Gemini/agy corrected the
synthetic passage in 4.11 seconds, but programmatic cursor movement supplied
neither fresh surrounding text nor cursor-location events. Cached evidence could
therefore not safely authorize document deletion. The complete cached-span and
delete-surrounding-text implementation and its now-obsolete tests were removed.

### Final native-preedit design

- A Passage token owns one composition on one engine. PREEDIT_TEXT capability is
  required. Unsupported or sensitive fields continue ordinary raw text entry.
- Each word updates visible inline preedit using COMMIT focus mode. No surrounding
  application text is read and no document deletion method is called.
- Success clears owned preedit and commits corrected text once.
- Failure, newer session, ordinary typing after stop, or shutdown finalizes raw
  owned preedit once. Native reset/focus-out already commits COMMIT-mode preedit,
  so engine handlers only revoke the token and never double-commit it.
- Only press/release state is read to handle typing after stop. Key values and
  keycodes are never inspected, logged or stored. Shortcut releases do not cancel
  hold-to-talk cleanup.
- Fourteen final focused tests pass via:
  `toolbox run --container fedora-toolbox-45 bobp make test ARGS='-q -k TestPassage'`.
  They cover visible preedit, one-shot cleaned commit, raw fallback exactly once,
  mismatch, native focus/reset, newer sessions, unsupported clients, typing,
  shortcut release, privacy latching, restore and overflow.

### Real GTK plus real Gemini acceptance

A private host `ibus-daemon --single --address unix:path=<temporary>/ibus.sock
--cache=none --emoji-extension=disable` ran with a nonexistent session-bus address,
empty display variables, and temporary configuration/cache directories. It could
not replace the user's session daemon or engine. A host Python GTK window used
the installed ibus input module and this private address. The window was destroyed
and the daemon terminated at the end.

The actual Gtk.Text delegate's `preedit-changed` signal verified that the first raw
word and then the complete phrase were visible inline. Gtk.Entry's committed
document remained `Before  after` while words were visible.

Actual AgyCleaner + CleanupMode then produced `Before Hello, world.  after`, with
the prefix and suffix unchanged. Observed end-to-end runs were 5.51, 3.51 and
**4.01 seconds** for this short synthetic passage. These are observed examples,
not a latency guarantee.

Final real-client acceptance output:

- PASS: first word visible as real Gtk inline preedit; document unchanged.
- PASS: complete raw phrase visible in Gtk inline preedit.
- PASS: actual Gemini/agy -> CleanupMode -> Gtk cleaned commit.
- PASS: CleanupMode simulated model failure finalizes raw text exactly once.
- PASS: Gtk move-cursor user action resets/commits raw composition once and
  refuses late cleanup.
- PASS: focus-out commits original exactly once to the old field; the other field
  is untouched and late cleanup is refused.

The model-failure scenario injected a failing cleaner into the real controller
while using the real GTK client, rather than forcing a live provider failure.
No microphone or user document was used.

Primary protocol evidence:
[IBus input-context reset and focus-out handling](https://github.com/ibus/ibus/blob/main/bus/inputcontext.c)
commits COMMIT-mode composition on reset/focus-out.
[IBus Engine reference](https://ibus.github.io/docs/ibus-1.5/IBusEngine.html)
documents the native preedit API.

## Alternatives

| Approach | Outcome | Reason |
|---|---|---|
| Cached surrounding text plus relative delete | Rejected | Real cursor-cache freshness cannot be guaranteed |
| Blind backspaces | Rejected | Can delete user edits or unrelated text |
| Buffered-only output | Rejected | Violates live-visible-word requirement |
| Engine-owned visible inline composition | Selected | Owns the exact editable span; never deletes document text |

## Conclusion and Follow-up

Proceed with native visible preedit, explicitly described in the window and guide.
The ordinary cleanup-off path continues committing words immediately.

**Compatibility limit:** application-controlled programmatic cursor placement need
not reset an IME composition. In that case the toolkit controls its own composition
placement; the app cannot promise every programmatic move cancels cleanup. Native
user navigation and focus changes were verified. This limitation does not authorize
deleting or overwriting any existing application text, and the implementation has
no such deletion path. Terminals and Electron clients still require their normal
IBus integration and may fall back to ordinary words.

Final production changes: `nerd_dock/ibus_engine.py` and
`tests/test_ibus_engine.py`. The parent owns orchestration, docs and full quality
gates. No commit, push, install, global shortcut or session-engine changes were made.

Disposable reproductions `/tmp/nerd_dock_input_probe.py` (rejected mutation
experiment) and `/tmp/nerd_dock_gtk_probe.py` (final real-client acceptance) were
removed by the parent after reviewing the final receipt. No probe process is left
running. The command used during the investigation was:
`flatpak-spawn --host env PYTHONPATH=/var/home/drusifer/Projects/nerd-dock python3 /tmp/nerd_dock_gtk_probe.py`.

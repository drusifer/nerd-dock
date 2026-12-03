# SEC-004: Cached IBus cursor evidence can authorize deletion at the wrong location

- **Severity:** High — normal cursor movement in a real supported-looking input
  client can cause the delayed cleanup path to delete unrelated document text.
- **Status:** Fixed — document deletion removed; native owned preedit selected
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-02 / Switch
- **Affected:** `nerd_dock/ibus_engine.py`, `IBusTextEntry.replace_passage` and
  cached surrounding/cursor state; Sprint 2 uncommitted implementation.
- **Class / reference:** Stale state / cross-application text integrity.

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Remove cached-state authorization for destructive replacement; choose fail-closed support or engine-owned visible preedit | Before further acceptance |
| Neo | Apply the selected design and add regression coverage for missing callbacks | Before implementation handoff |
| Trin | Reproduce with an actual isolated GTK field and verify safe target behavior | Before UAT pass |
| Switch | Review removal of unsafe deletion and new real-client evidence | Before security gate clears |

## Evidence

- **Detect:** Input-rewrite agent's isolated real Gtk.Entry probe, described in
  `agents/neo/input_rewrite_spike.md`, using the private IBus daemon and synthetic
  prefix/dictation/suffix field. The user desktop engine was not modified.
- **Observed:** Programmatic cursor movement after sealing produced no
  surrounding-text callback and no cursor-location hook; `_cursor_location` stayed
  `None`. The old surrounding snapshot can still equal `token.expected()` while
  the real client cursor has moved. Forcing the surrounding request does not
  establish a fresh acknowledgement because clients can suppress unchanged replies.
- **Confidence:** High; real client behavior, not inferred from mocks. The same
  missing-event issue must be considered before and after sealing.

## Impact and Reachability

The runtime cleanup result handler calls the native deletion operation relative
to the client's actual cursor. A cached full-text/cursor match is insufficient
evidence for that current location. This can corrupt unrelated text during normal
use without malicious input. Mock snapshots and the dedicated protocol client
cannot establish real toolkit callback guarantees.

## Recommendation

- **Fix:** Do not use cached surrounding text as authority for destructive edits.
  Fail closed in clients without reliable proof, or retain native engine-owned
  preedit visible while speaking and commit the final cleaned/original text once.
  If changing to preedit, explicitly review/display its user-visible behavior and
  preserve original text on failure/focus changes; do not silently claim committed
  live words remain identical.
- **Verify:** Actual GTK field with cursor movement, absent callbacks, focus loss,
  edits and failed cleanup. Unrelated prefix/suffix must remain untouched; there
  must be no guessed backspace/delete path. Run targeted regressions and existing
  quality gates after changes.
- **Alternatives rejected:** More cached coordinate checks or assuming a forced
  surrounding request yields fresh client state; neither is guaranteed by the
  observed real client. Blind key deletion is also unsafe.

## Risk Acceptance

Not accepted.

## Resolution evidence

The affected destructive operation was removed entirely from application source.
Cleanup-on now owns visible native IBus preedit and commits corrected/original
text once; it never deletes committed document text from cached coordinates.
The native-preview test suite covers no-deletion, exactly-once original fallback,
reset/focus and stale-result refusal. Actual isolated GTK probes show visible
preview, corrected commit, raw finalization and native cursor/focus reset behavior.
The old cached-span probe is retained only as root-cause evidence.

Final revised source suite: 90 passed including real Gemini, 86% coverage; latest
focused controller extraction 13 passed; lint and security gate passed. See
`../reviews/2026-12-02-sprint2-implementation.md` and final UAT evidence.

Severity: High | Verdict: No blocking findings | Owner: Neo

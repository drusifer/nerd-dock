# Sprint 2 source usability acceptance

- **Date / reviewer:** 2026-12-02 / Smith
- **Verdict:** APPROVE for current source scope
- **Evidence:** final `docs/sprints/UAT_PLAN_SPRINT2.md`, actual full-suite GTK
  widget/application execution and isolated GTK/controller/Gemini probe receipt.

The executed source command was `toolbox run --container fedora-toolbox-45 env
NERD_DOCK_LIVE_AGY=1 bobp make test`:90passed, including actual GTK window/action
tests. The dedicated live-field command was `flatpak-spawn --host env
PYTHONPATH=/var/home/drusifer/Projects/nerd-dock python3
/tmp/nerd_dock_gtk_probe.py`; its agent receipt records actual outputs and safe
disposal. These are executed-software checks; mock clipboard/cleaner failure
boundaries are explicitly identified rather than claimed as real provider failure.

| Probe | Expected / actual | Heuristic | Verdict |
|---|---|---|---|
| Fresh and existing configuration | Cleanup default off; remembered preference independent of Hold to talk; actual stateful action test passed | Consistency and user control | PASS |
| Visible first/whole words then correction | Actual Gtk preedit-changed observed both before a real model/controller final commit; prefix/suffix preserved | Visibility of status | PASS |
| Missing CLI / failed cleanup | Enable refused with actionable message; injected cleaner error in real controller/GTK finalized original once | Error recovery | PASS |
| Native cursor navigation/focus change | Raw composition committed once, late correction refused, other field untouched | Error prevention | PASS |
| Discoverability and status | Separate Cleanup label, live-preview/after-stop commitment explanation, Google destination and Cleaning text… distinct from mic state | Match with user expectations | PASS |
| Explicit recovery | Readonly original/cleaned view; actual button signal reached isolated clipboard only after click | User control | PASS |

No blocking UX findings remain. Native composition decoration/commit timing is
explicit; it preserves the owner's visible-words requirement without unsafe
document deletion. Programmatic cursor placement can retain toolkit composition
semantics and is documented. Unsupported clients keep ordinary words/manual
recovery. No universal terminal/Electron or installed-app acceptance is implied.

`rubric UAT: COVER=A STEPS=A FAIL=S DATA=S EVID=A`

Engineering lesson review: `WHEN=A WHAT=S RULE=S CAUSE=S PLACE=A`; the rule is
backed by the actual failed cached-span experiment and current native-preedit fix.
No new tests were repeated solely for a persona-specific count.

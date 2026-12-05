# SEC-008: Hold to talk can leave the mic open when Super is released first

- **Severity:** Low — audio keeps streaming to the speech server after the user believes the key is up; this change narrows an existing gap.
- **Status:** Open
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-05 / Switch
- **Affected:** `nerd_dock/portal_shortcut.py:95-103`, `nerd_dock/ibus_engine.py:131-132`
- **Class / reference:** Residual of missing key-release event

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Smith | Decide between a documented limitation and a maximum hold time | Next sprint |
| Trin | Manually check release order with focus outside a text field and with a very quick tap | Next UAT |

## Evidence

- **Reproduce / detect:** Code read; app not run.
- **Observed:** GNOME sends no Deactivated when Super comes up first (per the docstring). The only other release signal is the input method, which sees keys only when it is active and a field has focus. The guide states the "text field" condition but not what happens otherwise.
- **Confidence:** Medium; a manual check would settle it.

## Impact and Reachability

Hold to talk only. No new data recipient: the configured speech server, and entry into whatever field is focused.

## Recommendation

- **Fix:** Document that the mic stays on until Super+Z is pressed and released again, or cap hold duration.
- **Verify:** Trin's manual check.
- **Alternatives rejected:** Reading keys outside the input method would widen key access (SEC-001).

## Risk Acceptance

Not accepted

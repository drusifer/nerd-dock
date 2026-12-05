# SEC-006: Privacy summary in the docs predates Best, First and the names list

- **Severity:** Low — the feature sections disclose the new recipients, but the summary a reader trusts says only the selected model receives data.
- **Status:** Closed (fix verified)
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-05 / Switch
- **Affected:** `docs/USER_GUIDE.md:157`, `docs/USER_GUIDE.md:241`, `README.md:33`
- **Class / reference:** Incomplete data-sharing disclosure

## Next Action

None. Verified 2026-12-05 (Switch): `USER_GUIDE.md` "Text handling", "Best (Jev)" and "First", and `README.md` "Where your text goes", name every recipient and the names list.

## Evidence

- **Reproduce / detect:** Read the cited lines against `cleanup.py` `request_text`, `jev_judge.py` and `best_cleanup.py`.
- **Observed:** "Text handling" says transcript and context go to "the selected model through your own CLI account". Best and First send them to every checked model; Best also sends them, the names list and all candidate answers to TypeSafe; every request carries the names list. README does not say Best sends data to TypeSafe. The "First" bullet mentions only "your dictation".
- **Confidence:** High

## Impact and Reachability

A user could dictate sensitive text believing only one provider receives it.

## Recommendation

- **Fix:**
  - `USER_GUIDE.md` "Text handling", first sentence: "Enabling Cleanup sends the completed transcript, any text box context and your names list to the model providers in use: the selected model; every checked model with **Best (Jev)**, **First** or **Compare models**; and, with **Best (Jev)**, TypeSafe, which also receives the candidate answers."
  - `USER_GUIDE.md` "First": "your transcript, field context and names list go to all of their providers."
  - `README.md` after the Best sentence: "It sends your transcript, field context, names list and the candidate answers to TypeSafe."
- **Verify:** Re-read; no code change.
- **Alternatives rejected:** None

## Risk Acceptance

Not accepted

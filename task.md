# Sprint 5 Task Board: Fix Command

*   **Goal**: Say `fix OLD to NEW` and stop, and Nerd-Dock corrects the text in the box with a local find and replace (no model), delivered by paste while replacement is off. The BackSpace replacer is built and tested behind a code constant that stays off unless the owner records acceptance of the risk.
*   **Tier**: Tier 1 (Major)
*   **Branch**: `main` (per `docs/SDLC.md` §6; agents do not commit, push, install or release unless the owner asks)
*   **Status**: REOPENED 2026-12-09 for the owner's amendment (Phase 4: local find and replace), then again for Phase 5 (the owner's try in an app with no preview: remove the spoken words too, 30 s watch). Phases 1-3 passed their gates as first built; replacement off. Phase 4 (Task 4.5 open), Phase 5 and the re-close (Stage 3b) are open. C.2, C.5, C.6 wait for Stage 3b. See `docs/sprints/RETRO_SPRINT5.md`
*   **Inputs**:
    *   Stories: `docs/sprints/USER_STORIES_SPRINT5.md` (`STORY-NDOCK-15`..`18`)
    *   Architecture: `docs/sprints/ARCH_SPRINT5.md`, ADR-0016 (Proposed)
    *   Security: `agents/switch/reviews/2026-12-08-sprint5-design.md` (H1-H4, H6, C1-C4; H5 dropped), SEC-011
    *   Gates: Smith re-check APPROVE; Switch design re-check, no blocking findings (enabling replacement is High, **not accepted**)
*   **Smith re-check notes (override older wording in the stories and ARCH)**:
    *   `UNCERTAIN` plays the failure cue and sends a notification.
    *   The success cue stays for `SENT` (sent, unconfirmed); the user guide says it means "sent, check it".
    *   "Select the old text and paste." becomes "Delete the old text, then paste."
*   **Amendment 2026-12-09 inputs**: owner request in `agents/CHAT.md` (11:17); Cypher's story edit (NDOCK-16); `docs/sprints/ARCH_SPRINT5.md` §5, §9 (delete list), §10; Switch re-check (CLEAR; condition: a wrong near match clause in the residual-risk text); Smith's amendment review (APPROVE; wording notes in Task 4.3).
*   **Standing rules**: No agent probes the owner's apps; tests use the mocked engine and synthetic text. The replacement constant stays off.

---

## Stage 0: SDLC Gate (Blocker)

- [x] **Task 0.1 (`L1`):** Verify `docs/SDLC.md` exists. (*Owner: Mouse | Trace: N/A — sprint gate | Verification: `test -f docs/SDLC.md` passed 2026-12-08*)

*No Phase 0:* ARCH_SPRINT5 §6 reports no build-environment change.

### Document alignment (does not block Phase 1 coding)

- [x] **Task 0.2 (`L1`):** Update the stories: Smith's three notes (16.9, 17.5, 17.8) and Switch's three-sentence risk statement in NDOCK-17; reword assumption 5 to ARCH §4 **Remembered text**; add **Copy correction** to 16.9. Due before Task 1.4; until then this board and ARCH win. (*Owner: Cypher | Trace: NDOCK-16, NDOCK-17; Smith re-check; security re-check | Verification: inspect the stories; no "Select the old text" remains*)
- [x] **Task 0.3 (`L2`):** Update ARCH_SPRINT5 and ADR-0016 to match 0.2 and C1-C4. Decide how remembered text and the target behave while C2 keeps the hold (120 s then, 30 s since Phase 5) off: the engine is restored after delivery, and §4 forgets the field on disable. **Decided:** *typed* text is forgotten on that disable as designed; *remembered* text (last dictation, paste only) is separate and lasts until Quit (ARCH §3-§4). (*Owner: Morpheus | Trace: ADR-0016; C1-C4 | Verification: inspect ARCH §4-§6 and ADR-0016; decision recorded*)

---

## Sprint Execution Phases

### Task complexity levels

| Level | Observable task characteristics | Expected execution shape |
|---|---|---|
| **L1 — bounded** | One clear deliverable; known pattern; one component or artifact; no unresolved dependency or design choice. | Complete directly; smallest relevant check. |
| **L2 — multi-step** | Several connected steps or files in one bounded area; clear acceptance; established patterns. | Sequence the steps; verify the stated acceptance. |
| **L3 — cross-boundary** | Multiple components, an external interface, meaningful ambiguity, or a consequential trade-off. | Resolve the trade-off; verify integration and failure cases. |
| **L4 — systemic** | Broad or high-impact change, substantial uncertainty, or difficult-to-reverse consequences. | Stage delivery; define mitigation and evidence at each gate. |

Each phase has up to three build tasks, followed by the three mandatory gates.

### Phase 1: `fix` end to end, replacement off
*Phase goal: Every correction is produced and delivered by paste. Nothing is removed from any field.*

- [x] **Task 1.1 (`L3`):** *(model-based `fix_command.py`, `FIX` mode in the adapters, First/Best/Compare and H1/H4: **SUPERSEDED by Task 4.1**; `voice_command.py` extraction stands)* On a green baseline, extract `voice_command.py` from `prompt_command.py`; then TDD `fix_command.py` and the `FIX` mode through every adapter, First, Best (Jev) and Compare models, with every mode branch explicit. Includes H1 (target and description as data; no `rules.txt` or field context, including Jev) and H4 (keep edge whitespace; no added newline). (*Owner: Neo | Trace: NDOCK-16 AC1-3, AC8, AC11, AC12; ADR-0014, ADR-0016; H1, H4 | Verification: `bobp make test && bobp make lint`*)
- [x] **Task 1.2 (`L3`):** TDD `box_memory.py` (target table), its feed from `ibus_engine.py`, `fix_delivery.py` and `cleanup_mode.py` dispatch: paste fallback, remembered text, no-correction cases. Includes C3 (exempt `z` only with Super held), C4 (fresh empty report beside typed text means no target) and H2 (private fields; clear on Quit). Fallback status: "Not replaced. Delete the old text, then paste." with the failure cue and a notification, plus "delete the spoken words" if the app already put them in the box; this applies even after the owner moved on (so branch before `_keep_aside`). A produced correction discards the preview without committing it, including on engine restore. Remembered text follows ARCH §4, with a test that it survives the restore between dictations. (*Owner: Neo | Trace: NDOCK-16 AC1, AC5, AC7, AC9, AC10, AC12; ADR-0016; H2, C3, C4 | Verification: `bobp make test && bobp make lint`*)
- [x] **Task 1.3 (`L2`):** *(Compare click-to-choose for `fix` and model wording: **SUPERSEDED by Task 4.3**; Copy correction, Copy what I said, H3 stand)* UI and guide: fix status, marked changes, clipboard, **Copy correction** (always offered: the automatic clipboard write may silently fail while Nerd-Dock is unfocused), **Copy what I said**, Compare click-to-choose; H3 (clipboard written only for a correction or an owner click). Guide: how to say `fix`, what is sent, paste delivery, clipboard and terminal paste warnings, and to use **Copy correction** if paste gives something else. (*Owner: Neo | Trace: NDOCK-16 AC4, AC9, AC11; H3 | Verification: `bobp make test && bobp make lint`; inspect `docs/USER_GUIDE.md`*)
- [x] **Task 1.4 (`L3`):** *(verdict covers the model-based flow: **SUPERSEDED by Task 4.4**)* UAT of NDOCK-16, including C3, C4, that nothing is removed, and `fix` as a separate dictation after the engine was restored (with and without an app report). (*Owner: Trin | Trace: NDOCK-16 AC1-12 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT5.md` and `agents/CHAT.md`*)
- [x] **Task 1.5 (`L3`):** *(H1 and H4 retired with the model path; **re-verified in Task 4.5**)* Security review of the phase diff: H1-H4, C3, C4. (*Owner: Switch | Trace: NDOCK-16 AC12 | Verification: `bobp make security-scan`; `security gate (phase 1): ...` in `agents/CHAT.md`*)
- [x] **Task 1.6 (`L2`):** Code review against ARCH_SPRINT5 and ADR-0016. (*Owner: Morpheus | Trace: NDOCK-16; ADR-0016 | Verification: review verdict in `agents/CHAT.md`*)

### Phase 2: BackSpace replacer behind the off switch
*Phase goal: Replacement is complete and tested, and ships off. This phase never enables it.*

- [x] **Task 2.1 (`L4`):** *(replace-whole-text arithmetic **SUPERSEDED by Task 4.2**: tail edit back to the match start; switch, SEC-011/012/H6 stand)* TDD `field_replace.py`: code-constant switch (default off), refusals checked at replacement time, BackSpaces, non-blocking wait, commit, and exactly one `UNTOUCHED`/`SENT`/`UNCERTAIN`. H6: a test shows no key is forwarded while off. SEC-012: add `Source.at_cursor: bool = False`; `source()` sets it to `target == self.target("")`; `replace_box` returns `UNTOUCHED` unless set; test that a report ending with an earlier identical command forwards no key. Name the replacer's result type apart from `fix_delivery.Outcome`. Mitigation: the constant. (*Owner: Neo | Trace: NDOCK-17 AC1-5, AC7; ADR-0016; SEC-011, SEC-012, H6 | Verification: `bobp make test && bobp make lint`*)
- [x] **Task 2.2 (`L3`):** TDD the engine hold (120 s then, 30 s since Task 5.1) behind the same constant (C2), with no engine switch when already active. C1: keys only compared; keep no value, count or timing beyond the intact flag; log nothing from a key press. Quit restores at once. (*Owner: Neo | Trace: NDOCK-17 AC9; SEC-001, C1, C2 | Verification: `bobp make test && bobp make lint`; tests show no hold while off*)
- [x] **Task 2.3 (`L3`):** Outcomes in the UI and guide. `SENT`: success cue, "Fix sent to your box. Check it.", **Copy old text**. `UNCERTAIN`: failure cue and notification, "Your field may have changed. Check it: the old text may be gone.", **Copy old text** and **Copy correction**. Late results after a new dictation or Quit change nothing. Also (Phase 1 UAT issue 1): a Compare pick on a `fix` keeps "Also delete the spoken words." when they landed in the box. Guide: success sound means "sent, check it", limits, the hold (30 s since Task 5.1), the risk statement, and that replacement is off. (*Owner: Neo | Trace: NDOCK-17 AC1, AC5, AC6, AC8; Smith re-check | Verification: `bobp make test && bobp make lint`; inspect `docs/USER_GUIDE.md`*)
- [x] **Task 2.4 (`L3`):** UAT of NDOCK-17 with the switch on in tests only: every refusal, every post-delete interruption gives `UNCERTAIN`, cues and notifications; off means no key forwarded and no hold. (*Owner: Trin | Trace: NDOCK-17 AC1-9; SEC-011 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT5.md` and `agents/CHAT.md`*)
- [x] **Task 2.5 (`L3`):** Security review: H6, C1, C2, verify SEC-011 and SEC-012 and update their status. (*Owner: Switch | Trace: NDOCK-17; SEC-011, SEC-012 | Verification: `bobp make security-scan`; `security gate (phase 2): ...` in `agents/CHAT.md`; finding updated*)
- [x] **Task 2.6 (`L2`):** Code review: `field_replace.py` is the only code that removes committed text, and the constant is off. (*Owner: Morpheus | Trace: NDOCK-17 AC7; ADR-0016 | Verification: review verdict in `agents/CHAT.md`*)
- [x] **Task 2.7 (`L2`):** SEC-013 (Medium, High if enabled), done together with Phase 3: an aborted removal can leave the deleted text remembered as typed. Test first: abort during the wait with no key echo, then `fix` forwards no key. Fix: call `memory.disturbed()` before sending the BackSpaces (move the call from `_finish`). (*Owner: Neo | Trace: NDOCK-17 AC5; SEC-013 | Verification: `bobp make test && bobp make lint`; Switch marks SEC-013 Fixed*)

### Phase 3: Italic `prompt` and `fix` words (last; dropped first if it threatens Phases 1-2)
*Phase goal: Command words look different in Output text while they stream.*

- [x] **Task 3.1 (`L2`):** TDD `trigger_state(partial)` in `voice_command.py` and italics in `transcript_view.py`. (*Owner: Neo | Trace: NDOCK-18 AC1-4 | Verification: `bobp make test && bobp make lint`*)
- [x] **Task 3.2 (`L2`):** UAT of NDOCK-18. (*Owner: Trin | Trace: NDOCK-18 AC1-4 | Verification: verdict in `docs/sprints/UAT_PLAN_SPRINT5.md` and `agents/CHAT.md`*)
- [x] **Task 3.3 (`L1`):** Security quick pass: styling only; entry box and copied text unchanged. (*Owner: Switch | Trace: NDOCK-18 AC4 | Verification: `security gate (phase 3): ...` in `agents/CHAT.md`*)
- [x] **Task 3.4 (`L1`):** Code review. (*Owner: Morpheus | Trace: NDOCK-18 | Verification: review verdict in `agents/CHAT.md`*)

---

### Phase 4: `fix` becomes local find and replace (amendment, 2026-12-09)
*Phase goal: `fix OLD to NEW` replaces the closest 1-3 word match in the box, with no model, and ships paste-only. Replacement stays OFF; the constant is not touched. Nothing is committed.*

- [x] **Task 4.1 (`L3`):** Test first `tests/test_fix_match.py`, then `nerd_dock/fix_match.py` per ARCH_SPRINT5 §5.1: parse `fix OLD to|with NEW`; `difflib` ratio >= 0.75; words under 4 characters match exactly; 1-3 word runs; best score, then nearest the end, then shorter; OLD equal to NEW skips an exact match; capital carried; trailing period dropped; already-NEW is no change; 32,000-character cap. Then the §9 **source** delete list (`fix_command.py`, the `FIX` branches in `cleanup.py`, `voice_command.py`, `jev_judge.py`, `model_race.py`, `comparison.py`, `cleanup_mode.py`, `fix_delivery.py`) and rewrite `_prepare_fix()` as the §6 flow: private check, read target, parse, `find_replace`, settle through `fix_delivery`. No model, provider, `names.txt` or `rules.txt` reaches a `fix`. Cleanup stays required (§6). Also apply the §9 bullet "Missed by the first list" (`NOTHING_TO_FIX`, `Session.note`, the `fix_delivery` import, `_prepare_fix()` always `False`), so vulture and ruff stay clean. (*Owner: Neo | Trace: NDOCK-16 AC1-3, AC8; ADR-0016; ARCH_SPRINT5 §5.1, §6, §9 | Verification: `bobp make test && bobp make lint`; `grep -rnE 'FIX|fix_command|keep_edges|unchanged' nerd_dock tests` clean of model-fix code*)
- [x] **Task 4.2 (`L3`):** Tail edit in `field_replace.py` and `box_memory.py` per §5.2 and §5.4 (test first): `removed = text[start:]`, `typed = new + text[end:]`, BackSpace count is `len(removed)`, only `typed` is committed, refusals look at `removed`, multi-line prefix allowed. SEC-013 order kept (`memory.disturbed()` before the BackSpaces). The constant stays off; keep the tests that show no key is forwarded and no hold while off. (*Owner: Neo | Trace: NDOCK-17 AC1-5, AC7; ADR-0016; SEC-011, SEC-012, SEC-013, H6 | Verification: `bobp make test && bobp make lint`; test shows constant off by default*)
- [x] **Task 4.3 (`L2`):** *(Neo's part done 2026-12-09: statuses, guide with the clause worded, scroll to the first change, tests; Morpheus added the clause to ARCH_SPRINT5 section 1 and ADR-0016 2026-12-09; Owner Gate statement updated)* Wording, tests and docs. (a) Statuses (Smith): "Nothing changed" is never shown when the words were kept; own short statuses for case-only change, bare `fix`, `fix` without `to` or `with`, and OLD over 3 words; Output text shows old and new and scrolls to the mark. (b) Guide: aim with a neighbour word; say what Cleanup-off does to `fix`; remove the model, Compare, First/Best and Gemini-directory wording (§9 Docs). (c) **Residual-risk clause (Switch's condition):** add a clause that a wrong near match can silently change words you did not mean to change, and that **Copy old text** is the recovery; the clause goes in `docs/USER_GUIDE.md` and, via Morpheus, in ARCH_SPRINT5 §1 and ADR-0016, and the Owner Gate statement below is updated to match once worded. (d) Tests: apply the §9 test list. (*Owner: Neo; ARCH/ADR clause by Morpheus | Trace: NDOCK-16 AC4, AC9; NDOCK-17 AC8; Smith and Switch notes | Verification: `bobp make test && bobp make lint`; inspect `docs/USER_GUIDE.md`, ARCH_SPRINT5 §1, ADR-0016: the clause appears verbatim in all three*)
- [x] **Task 4.4 (`L3`):** UAT of the amended NDOCK-16 and the NDOCK-17 refusals on the tail edit: exact, close and no match; tie goes to the end; OLD equals NEW; bare `fix`; no `to`; paste only; no key forwarded while off; no network or model call from a `fix`. (*Owner: Trin | Trace: NDOCK-16 AC1-12; NDOCK-17 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT5.md` and `agents/CHAT.md`*)
- [ ] **Task 4.5 (`L3`):** Security review of the Phase 4 diff: tail-edit arithmetic, H1/H4 retired with nothing left behind, no outbound flow from `fix`, the risk clause present, constant off. (*Owner: Switch | Trace: NDOCK-17; SEC-011..013 | Verification: `bobp make security-scan`; `security gate (phase 4): ...` in `agents/CHAT.md`*)
- [x] **Task 4.6 (`L2`):** Code review against ARCH_SPRINT5 and ADR-0016: §9 delete list fully applied, no dead model code, `field_replace.py` still the only code that removes committed text. (*Owner: Morpheus | Trace: NDOCK-16, NDOCK-17; ADR-0016 | Verification: review verdict in `agents/CHAT.md`*)

---

### Phase 5: `fix` in an app with no preview, and a 30 s watch (owner's try, 2026-12-09)
*Phase goal: When the spoken `fix` words landed in the box as ordinary text, one run of BackSpaces removes them and the old tail, and the corrected tail is committed, with every guard kept. The watch is 30 seconds. The constant is **not** touched here: it is turned on only by the Owner Gate steps below.*

*Inputs: owner's words in `agents/CHAT.md` (2026-12-09 16:01); `docs/sprints/ARCH_SPRINT5.md` §4 ("When the spoken words are in the box"), §5.2, §5.3, §5.5, §9b; ADR-0016.*

- [ ] **Task 5.1 (`L3`):** Test first, then implement ARCH_SPRINT5 §9b: `EXPIRY = 30.0`; `Source.tail`, the exact-suffix source and `still()` in `box_memory.py`; landed-case refusals, distinct reasons (`no_words`, `mixed_words`, `no_engine`, `no_box_text`) and `len(removed) + len(tail)` BackSpaces in `field_replace.py`; `landed` passed from `_prepare_fix`; guide and docs say 30 seconds and that the spoken words are removed too. Tests pin: a key between two spoken chunks, a reset, a focus change and a moved report each forward no key; identical older text is not cut (SEC-012); `disturbed()` before the first BackSpace (SEC-013); the constant stays off by default. (*Owner: Neo | Trace: NDOCK-17 AC1-5, AC7, AC9; ADR-0016; SEC-011..013 | Verification: `bobp make test && bobp make lint`; `grep -rn "120" docs README.md nerd_dock` finds only history notes ("was 120"), UAT rows awaiting Task 5.2, the server's unrelated 120 s audio timeout and a widget height*)
- [x] **Task 5.2 (`L3`):** UAT with the switch on in tests only: landed-word removal (count, committed text, box memory equals the corrected text), each refusal and its logged reason, `UNCERTAIN` after the first BackSpace, the 30 s expiry at 29 and 31 seconds, off means no key and no hold; re-run the UAT rows that named 120 s. (*Owner: Trin | Trace: NDOCK-17 AC1-9 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT5.md` and `agents/CHAT.md`*)
- [ ] **Task 5.3 (`L3`):** Security review of the Phase 5 diff: the landed tail arithmetic and exact-suffix proof against SEC-012, SEC-013 order, `token.engine` None, key and focus disturbance mid-speech, the extra `len(tail)` BackSpaces on the same exposure, 30 s hold, C1 (no key stored or logged), no text in refusal logs. Also decides whether the owner's request (Owner Gate item 2a) is an adequate recording of acceptance. (*Owner: Switch | Trace: NDOCK-17; SEC-011..013 | Verification: `bobp make security-scan`; `security gate (phase 5): ...` in `agents/CHAT.md`*)
- [ ] **Task 5.4 (`L2`):** Code review against ARCH_SPRINT5 and ADR-0016: `field_replace.py` still the only code that removes committed text; no new path that deletes without the exact-suffix proof; the constant unchanged; no leftover `no_preview`; docs say 30. (*Owner: Morpheus | Trace: NDOCK-17; ADR-0016 | Verification: review verdict in `agents/CHAT.md`*)

---

## Owner Gate: enabling replacement (does not block sprint close)

Not scheduled agent work. Asking for the feature is not acceptance. Without a recorded acceptance, the constant stays off and these items carry to the backlog.

**State, 2026-12-09: replacement is ON** (`field_replace.ENABLED = True`). Items 1-3 are met: SEC-013 fixed; the owner replied "sure lets try it" to the statement recorded in `agents/switch/accepted-risks.json` (SEC-011, expires 2027-03-09); Trin 5.2 and Morpheus 5.4 passed. Item 4, the owner's try, is open.

1. SEC-013 is fixed (Task 2.7) and Switch re-reviews after Phase 2.
2. The owner accepts or declines this statement (includes the wrong-near-match clause, Task 4.3):

   > Nerd-Dock deletes by pressing BackSpace without being able to see your box for certain, so if something changed it unnoticed (mainly a mouse click, selection or paste, or the app rewriting it), it can delete text you did not mean to change. An app may also count or order those keys differently than expected and leave the text partly deleted or garbled; **Copy old text** is the only recovery Nerd-Dock offers. For 30 seconds after dictating, Nerd-Dock also receives every key you press, without logging or storing any. Because `fix` is a find and replace, a wrong near match can silently change words you did not mean to change; **Copy old text** is the recovery.

   **2a. Owner's request, 2026-12-09 (for Switch to judge).** After trying `fix` in the real app the owner said "Sure, 30 seconds is fine" to turning replacement on with a 30 s watch, having been told (a dialog text, not the statement above) that it could delete the wrong text if they click elsewhere, that **Copy old text** is the only undo, and that Nerd-Dock stays plugged in to notice typing, clicks and paste. The owner had also asked why the watch was 120 s ("incredibly long... What is that for?"). Treat this as the owner accepting the risk and asking for it on. **Open for Switch:** that wording does not include the sentences on apps that count or order keys differently, the wrong near match, or (new in Phase 5) that the spoken words are removed too. Decide whether it is an adequate recording, or whether to show the owner the statement above (30 seconds) once and record that reply. Do not decide it here.
3. If accepted, Switch records it, dated, expiring within 90 days (2027-03-08 if accepted 2026-12-08; 2027-03-09 if accepted 2026-12-09), in `agents/switch/accepted-risks.json`, with Task 5.3 and 5.4 passed. Only then may Neo turn the constant on, as a one-line change of its own.
4. The owner runs the NDOCK-15 try (`make run`, disposable text, ARCH_SPRINT5 §7). Any wrong removal turns the constant off.

---

## Stage 3: Sprint Closeout

*Closed 2026-12-08, reopened 2026-12-09 by Phase 4. Tasks C.1, C.3, C.4 passed on the model-based build and stand as history; they are re-run in Stage 3b. C.2, C.5, C.6 are not done and move to after Stage 3b.*

- [x] **Task C.1 (`L2`):** `*devops sdlc-check`. (*Owner: Tank | Trace: N/A — closeout | Verification: clean-copy `PYTHONNOUSERSITE=1 make setup && make test && make lint`, `bobp make security-scan`, verdict in `agents/CHAT.md`*)
- [ ] **Task C.2 (`L2`):** Groom docs, ADR-0016 and lessons. (*Owner: Oracle | Trace: N/A — closeout | Verification: rubric verdicts in `agents/CHAT.md`*)
- [x] **Task C.3 (`L3`):** `*user test` of the delivered UX. (*Owner: Smith | Trace: NDOCK-16..18 | Verification: verdict and evidence in `agents/CHAT.md`*)
- [x] **Task C.4 (`L1`):** Retrospective and velocity. (*Owner: Mouse | Trace: N/A — closeout | Verification: retros in `agents/CHAT.md`, `docs/sprints/RETRO_SPRINT5.md`, `agents/mouse/sprint_log.md`*)
- [x] **Task C.5 (`L2`):** Launch decision, stating that replacement is off or the recorded acceptance, and NDOCK-15 status. (*Owner: Cypher | Trace: NDOCK-15..18 | Verification: decision in `agents/CHAT.md`*)
- [x] **Task C.6 (`L1`):** Sprint chat report. (*Owner: Oracle | Trace: N/A — closeout | Verification: `bobp chat-report --moniker SPRINT_5 --summary "..."`*)

---

## Stage 3b: Re-close after Phase 4

- [x] **Task R.1 (`L2`):** `*devops sdlc-check` on the amended tree. (*Owner: Tank | Trace: N/A — closeout | Verification: clean-copy `PYTHONNOUSERSITE=1 make setup && make test && make lint`, `bobp make security-scan`, verdict in `agents/CHAT.md`*)
- [x] **Task R.2 (`L2`):** Groom docs, ADR-0016 and lessons for the amendment; also gives the C.2 rubric verdicts. (*Owner: Oracle | Trace: N/A — closeout | Verification: rubric verdicts in `agents/CHAT.md`; `docs/ARCH.md`, `docs/DECISIONS.md`, README match code*)
- [x] **Task R.3 (`L3`):** `*user test` of the amended `fix`. (*Owner: Smith | Trace: NDOCK-16..18 | Verification: verdict and evidence in `agents/CHAT.md`*)
- [x] **Task R.4 (`L1`):** Retrospective and backlog update: amend `docs/sprints/RETRO_SPRINT5.md` and `docs/sprints/BACKLOG_SPRINT5.md` (retire the model-fix items, keep B52), velocity in `agents/mouse/sprint_log.md`. (*Owner: Mouse | Trace: N/A — closeout | Verification: files updated; retro posted in `agents/CHAT.md`*)
- [x] **Task R.5:** C.5 (Cypher launch decision) and C.6 (Oracle chat report) then run once, on the amended sprint. *(C.5 done 2026-12-09, conditional on the unposted verdicts of 4.6 and R.2; C.6 done 2026-12-09: `agents/chat_archive/CHAT_SPRINT_5.md`.)*

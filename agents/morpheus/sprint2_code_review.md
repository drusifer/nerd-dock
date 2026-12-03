# Sprint 2 final source review

- **Reviewer / date:** Morpheus / 2026-12-02
- **Verdict:** APPROVE for source delivery; no installed-app release performed
- **Scope:** cleanup adapter/controller, IBus native-preview lifecycle, final STT
  flush ordering, independent window action/toggle and explicit recovery.

The final code follows revised ADR-0007. Cleanup-off commits ordinary words
immediately. Cleanup-on owns native visible preedit and commits corrected/original
text once; no cached surrounding-text deletion or guessed backspace remains.
Token invalidation/native reset prevents a late cleaned result from delivering
into another focused field. Programmatic cursor positioning retains toolkit-owned
composition semantics, disclosed rather than falsely promised to be detected.

Responsibilities remain separate: STT flushes and reports final completion;
Dictation owns mic/stream lifecycle; CleanupMode bounds per-session events and
latest jobs/results on GTK; AgyCleaner alone handles CLI I/O. Completion drains
word callbacks before processing and receiver STOPPED follows the last callback.
The last result-helper extraction preserves ordering, reduces complexity and
passes the 13 affected controller tests. No new runtime Python dependency or
build mechanism was introduced.

Reviewed error/focus/new-session/quit paths preserve original preedit once and
prevent late insertion. Missing CLI/config-save failure keeps action state honest;
the switch is independent of Hold to talk. Recovery is readonly and clipboard
mutation requires explicit Copy cleaned text. Model prompt and errors contain no
surrounding application text; untrusted spoken instructions cannot grant CLI tools.

Evidence: revised full suite90pass with real Gemini,3 existing deprecation warnings,
86% coverage; affected helper tests13pass; latest lint with no C-or-worse functions;
git-aware gitleaks108commits/no leaks; actual isolated GTK preview/model4.01s,
injected cleanup-error original commit once, user navigation/native reset and
focus-out old-field-only finalization. Trin mapped all ACs to8 source PASS
scenarios; Switch phase2/4 gates clear and SEC-004 fixed.

No source blockers remain. Known operational limits are optional owner-authenticated
agy1.5.22 compatibility, transient/failed CLI record residue, remote service data
handling, toolkit composition support and no exhaustive terminal/Electron/mic
matrix. These are documented, not evidence of universal compatibility.

`rubric LOOP_IMPL: TFIRST=A VERIF=S MODUL=A REGRESS=A BUDGET=A`

Follow-ups: retain a reusable isolated real GTK regression probe if this lifecycle
changes; broader target-app UAT belongs to installation/use feedback, not a claim
made by this source delivery. Commit, push, versioning and app installation remain
separate owner-controlled actions under the SDLC.

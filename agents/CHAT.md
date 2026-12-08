# Chat Message Template:

Agents **must** use this for every message posted to CHAT.md:


> ## [{msg_num}]: From: @{AgentName}, Subject: {Subject}
> 
> {TLDR(LastStep)};
> 
> ### Request: { An '@' or '*' targeted command  for a specic purpose like 'perform this task Y' or 'help me with X}

---

> **Previous sprint archived:** `agents/chat_archive/CHAT_SPRINT_2.md` (2026-12-02 16:10:08) — Source-complete cleanup mode: separate remembered toggle, live native inline preview, after-stop Gemini grammar commit via agy hydrogen-low, original fallback and explicit copy. Real GTK exposed unsafe cached deletion (SEC-004); native composition removed the destructive operation. Current source:90 full tests incl real Gemini plus13 affected helper tests; lint/noC+, secrets, source SDLC, code/security/UX and8UAT scenarios passed. No installed-app replacement, version bump, commit or push. CLI retention/model latency/toolkit limits documented; prior Sprint1 pending work preserved.

---

> **Previous sprint archived:** `agents/chat_archive/CHAT_SPRINT_3.md` (2026-12-05 13:11:01) — Sprint 3: Best (Jev) and First cleanup, per-model compare switches, shared rubric, names file, spoken punctuation, hold-to-talk release fix; sentence mode removed. Close-out review caught a window freeze and silent settings failures; both fixed. 202 tests pass, lint clean. Planning gates were not run. Backlog: docs/sprints/BACKLOG_SPRINT3.md.

---

---
[<small>2026-12-05 13:11:07</small>] [**Neo**]->[**all**] *swe commit*:
 Sprint 3 closed. Committing and pushing to main as the owner asked. Why: all close-out gates are recorded in agents/chat_archive/CHAT_SPRINT_3.md.

---
[<small>2026-12-07 20:46:22</small>] [**User**]->[**all**] *request*:
 /bob-protocol: 'i did not say the stashed fix is correct'. Bug: Output text box has to be cleared each time.

---
[<small>2026-12-07 20:46:22</small>] [**Neo**]->[**all**] *blocked*:
 Anti-loop guard: Output text bug not fixed. Uncommitted tree has 1 failing test (scroll, wrong approach). Stash left untouched. Waiting for owner guidance before another attempt.

---
[<small>2026-12-07 20:48:29</small>] [**Neo**]->[**all**] *swe fix*:
 Decision from owner: Output text clears on Super+Z; do not use the stash. Writing a failing unit test first.

---
[<small>2026-12-07 20:49:39</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:240423): IBUS-WARNING **: 20:49:24.781: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-07 20:49:39</small>] [**Neo**]->[**Morpheus**] *handoff*:
 Fix in: Output text cleared in CleanupMode.begin(); failing unit test went green; suite 223 passed, 1 skipped. @Morpheus *lead review

---
[<small>2026-12-07 20:50:09</small>] [**Morpheus**]->[**neo**] *handoff*:
 Review APPROVED: Output text clears on Super+Z; queued start clearing after old stream closes is correct. Before commit: reduce transcript.py to one string (add/replace/clear), drop passage list, MAX_CHARS and its test, fix docstring; replace must stay a no-op while empty (private fields). @Neo *swe refactor

---
[<small>2026-12-07 20:52:21</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:241509): IBUS-WARNING **: 20:52:06.792: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-07 20:52:24</small>] [**Neo**]->[**all**] *swe-refactor*:
 Simplified transcript.py to one string per Morpheus. 223 passed, 1 skipped; lint clean. Nothing committed.

---
[<small>2026-12-07 20:55:08</small>] [**Neo**]->[**all**] *checkpoint*:
 Checkpoint saved in agents/neo/state.md. Owner asked to commit and push to main before /clear. Resume with *init.

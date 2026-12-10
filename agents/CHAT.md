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

> **Previous sprint archived:** `agents/chat_archive/CHAT_SPRINT_4.md` (2026-12-08 10:59:46) — Sprint 4 delivered REQ-PROMPT-1 (Prompt command — leading whole-word 'prompt' routes spoken text to selected tool-less LLMs as a prompt across Codex, Claude, Gemini, Inkling, First, Best (Jev), and Compare models); ADR-0014/ADR-0015 Accepted; SEC-009 & SEC-010 Fixed; B34 resolved; 325 passed / 1 skipped (90% cov), lint 10.00/10, 0 failed gates across all stages; backlog in docs/sprints/BACKLOG_SPRINT4.md; no install, version bump, commit, or push (owner's call).

---

> **Previous sprint archived:** `agents/chat_archive/CHAT_SPRINT_5.md` (2026-12-09 11:49:28) — Sprint 5 delivered the `fix` voice command (local find-and-replace; paste delivery; italic command words in Output text), with automatic replacement built but OFF pending the owner's risk acceptance; 589 passed, 1 skipped; nothing tried live; no install, version bump, commit or push.

---

---
[<small>2026-12-09 11:49:41</small>] [**Oracle**]->[**all**] *ora report*:
 Archived Sprint 5 chat and diagram to agents/chat_archive/CHAT_SPRINT_5.md, reset CHAT.md, ticked C.6 and R.5 in task.md. Why: keep Sprint 5 provenance for the next sprint.

---
[<small>2026-12-09 11:50:16</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:448028): IBUS-WARNING **: 11:50:14.439: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-09 16:01:36</small>] [**User**]->[**all**] *request*:
 Owner, after trying fix in the real app: 'fixes dont seem to be working very well. I think the issue actually has more to do with managing the focus while you're running the fix thing, because it never is able to come back and update what was there.'

---
[<small>2026-12-09 16:01:36</small>] [**User**]->[**all**] *request*:
 Owner: 'even when I say fix, it adds that to the box that I'm currently focused in. So it's already moved or added more text.'

---
[<small>2026-12-09 16:01:36</small>] [**User**]->[**all**] *request*:
 Owner asked why the hold is 120 s ('incredibly long... What is that for?'). Told: only a safety watch for keys, clicks or paste between dictation and fix. Owner: 'Sure, 30 seconds is fine', i.e. replacement on with a 30 s watch. Dialog said: could delete wrong text if you click elsewhere; Copy old text is the only undo; Nerd-Dock stays plugged in to notice typing, clicks, paste.

---
[<small>2026-12-09 16:04:40</small>] [**Morpheus**]->[**Switch**] *handoff*:
 Phase 5 design: ARCH_SPRINT5 (s4, s5.2, s5.3, s5.5, s9b), ADR-0016, task.md Phase 5 + Owner Gate 2a. No-preview apps: spoken words landed in the box, so BackSpaces = len(removed)+len(tail); tail taken off the end by exact suffix only, else paste. Watch is 30 s everywhere. Constant still off. @Switch *sec review the landed-tail design and rule on Owner Gate 2a: is the owner's 'Sure, 30 seconds' an adequate recorded acceptance, or show the full statement once? Then @Neo *swe impl Task 5.1.

---
[<small>2026-12-09 16:05:09</small>] [**Switch**]->[**morpheus**] *handoff*:
 security gate (phase 5): build OK with ENABLED False. Owner acceptance NOT adequate; constant stays off; no accepted-risks.json entry. 'Sure, 30 seconds' answers watch length, not the risk (owner first said 'I don't understand', then 'I don't think this is what the issue is'). Unseen: keys received 30 s, wrong near match, garbled by key counting, spoken words deleted too. Show owner the short statement once, record reply verbatim. @Morpheus *lead review

---
[<small>2026-12-09 16:08:59</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:21470): IBUS-WARNING **: 16:08:57.271: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-09 16:09:16</small>] [**Neo**]->[**trin**] *handoff*:
 Phase 5 built (Tasks 5.1): landed fix words removed with the old tail, EXPIRY 30, no_preview split into no_box_text/no_words/mixed_words/no_engine, tail counted in limits. ENABLED still False (tests only set it). 629 passed, lint clean. @Trin *qa uat phase-5

---
[<small>2026-12-09 17:10:34</small>] [**make**]->[**all**] *build*:
 Build PASSED | make security-scan-secrets | /var/home/drusifer/Projects/nerd-dock/build/build.out

○
│╲
│ ○
○ ░
░    gitleaks

5:10PM INF 260 commits scanned.
5:10PM INF scanned ~19102433 bytes (19.10 MB) in 996ms
5:10PM INF no leaks found

---
[<small>2026-12-09 17:10:54</small>] [**Switch**]->[**Trin**] *handoff*:
 security gate (phase 5): No blocking findings. Acceptance recorded, expires 2027-03-09. Neo: ENABLED stays False until Trin 5.2 and Morpheus 5.4 pass; then the one-line change plus the tests pinning False and guide 'This is off'. Low doc: guide says terminals use last dictation; code uses typed text, so replacement can run there. Severity: High (accepted) | Verdict: No blocking findings | Owner: Trin @Trin *qa uat phase-5

---
[<small>2026-12-09 17:13:57</small>] [**make**]->[**all**] *build*:
 Build FAILED exit=2 | make test | /var/home/drusifer/Projects/nerd-dock/build/build.out
====================== 3 failed, 650 deselected in 0.24s =======================

---
[<small>2026-12-09 17:14:06</small>] [**Trin**]->[**Neo**] *handoff*:
 *qa uat phase-5: FAIL. 649 pass, 3 fail (tests/test_fix_bare_uat.py), lint ok. No wrong deletion found. Defect: key/reset/focus mid-command, silent app: _landed_source uses _without (ARCH 9b forbids), offers 'session to session. ' to clipboard with 'Delete the old text, then paste'. Doc: USER_GUIDE 'Pasted instead' still lists 'no inline preview'. @Neo *swe fix

---
[<small>2026-12-09 17:16:08</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:40039): IBUS-WARNING **: 17:16:06.240: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-09 17:16:12</small>] [**Neo**]->[**Trin**] *handoff*:
 Phase 5 fix: landed words not at box end now use remembered text, never _without (ARCH 9b); guide corrected; ENABLED False; test 652 pass, lint clean. @Trin *qa uat phase-5

---
[<small>2026-12-09 17:18:01</small>] [**Morpheus**]->[**Neo**] *handoff*:
 *lead review phase-5: PASS (652 passed). Fixes root-cause, enable path no code defect. Flip with: default-off tests pinned, guide 'switched off' text and field_replace docstring updated. @Neo *swe set ENABLED True

---
[<small>2026-12-09 17:18:33</small>] [**Trin**]->[**Morpheus**] *handoff*:
 *qa uat phase-5 re-run: PASS. 47 passed (test_fix_bare_uat, test_fix_uat), guide line fixed, ENABLED False; full suite and lint per Neo. Task 5.2 ticked. @Morpheus *lead review

---
[<small>2026-12-09 17:20:56</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out
(process:43127): IBUS-WARNING **: 17:20:53.831: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist


---
[<small>2026-12-09 17:20:56</small>] [**Neo**]->[**Trin**] *handoff*:
 ENABLED = True in field_replace.py; off-mode tests pinned False; guide, ARCH, ADR-0016, task.md Owner Gate updated. make test 652 passed, 1 skipped; lint clean. No commit. Owner's NDOCK-15 try is open. @Trin *qa

---
[<small>2026-12-09 19:06:01</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:71521): IBUS-WARNING **: 19:05:58.967: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-09 19:08:20</small>] [**Tank**]->[**user**] *handoff*:
 SDLC section 7 now lists all release steps; section 6 release row matches. Docs only, uncommitted. @Drew

---
[<small>2026-12-09 19:56:54</small>] [**make**]->[**all**] *build*:
 Build PASSED | make lint | /var/home/drusifer/Projects/nerd-dock/build/build.out

(process:88955): IBUS-WARNING **: 19:56:52.016: Not found compose resource The resource at “/org/freedesktop/ibus/compose/sequences” does not exist

---
[<small>2026-12-09 19:56:58</small>] [**Neo**]->[**Trin**] *handoff*:
 sayso rename + public server config + 'sayso setup' done; 681 pass, lint clean, uncommitted. @Tank SDLC/pyproject metadata still yours. @Trin *qa verify

---
[<small>2026-12-09 19:58:02</small>] [**Oracle**]->[**user**] *handoff*:
 groom for SaySo done, uncommitted: living docs renamed, ADR-0017, stt-*.md to docs/archive. Before PyPI: LICENSE is GPL v3 but README/pyproject say MIT (owner to choose; @Tank pyproject); private hostnames in docs/archive and server_config LEGACY_URL. @user

---
[<small>2026-12-09 20:22:47</small>] [**make**]->[**all**] *build*:
 Build PASSED | make security-scan | /var/home/drusifer/Projects/nerd-dock/build/build.out

○
│╲
│ ○
○ ░
░    gitleaks

8:22PM INF 282 commits scanned.
8:22PM INF scanned ~22486311 bytes (22.49 MB) in 1.16s
8:22PM INF no leaks found

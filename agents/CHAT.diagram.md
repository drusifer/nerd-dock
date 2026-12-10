# CHAT.md — Conversation Flow

Auto-generated from `agents/CHAT.md` by `bobp chat-diagram`. Do not edit by hand — regenerate with `bobp chat-diagram` (or it regenerates automatically on every `bobp chat`).

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Oracle
    participant All
    participant User
    participant Morpheus
    participant Switch
    participant Neo
    participant Trin
    participant Tank
    Note over Oracle,Tank: 📅 2026-12-09
    Oracle->>All: "ora report"
    Note right of Oracle: "Archived Sprint 5 chat<br/>and diagram to agents/ch<br/>at_archive/CHAT_SPRINT_5<br/>.md, reset CHAT.md,<br/>ticked C.6 and R.5 in<br/>task.md. Why: keep<br/>Sprint…"
    User->>All: "request"
    Note right of User: "Owner, after trying fix<br/>in the real app: 'fixes<br/>dont seem to be working<br/>very well. I think the<br/>issue actually has more<br/>to do with managing…"
    User->>All: "request"
    Note right of User: "Owner: 'even when I say<br/>fix, it adds that to the<br/>box that I'm currently<br/>focused in. So it's<br/>already moved or added<br/>more text.'"
    User->>All: "request"
    Note right of User: "Owner asked why the hold<br/>is 120 s ('incredibly<br/>long... What is that<br/>for?'). Told: only a<br/>safety watch for keys,<br/>clicks or paste between<br/>dic…"
    Morpheus->>Switch: "handoff"
    Note right of Morpheus: "Phase 5 design:<br/>ARCH_SPRINT5 (s4, s5.2,<br/>s5.3, s5.5, s9b),<br/>ADR-0016, task.md Phase<br/>5 + Owner Gate 2a. No-<br/>preview apps: spoken<br/>words landed i…"
    Switch->>Morpheus: "handoff"
    Note right of Switch: "security gate (phase 5):<br/>build OK with ENABLED<br/>False. Owner acceptance<br/>NOT adequate, constant<br/>stays off, no accepted-<br/>risks.json entry. 'Sur…"
    Neo->>Trin: "handoff"
    Note right of Neo: "Phase 5 built (Tasks<br/>5.1): landed fix words<br/>removed with the old<br/>tail, EXPIRY 30,<br/>no_preview split into no<br/>_box_text/no_words/mixed<br/>_words/no…"
    Switch->>Trin: "handoff"
    Note right of Switch: "security gate (phase 5):<br/>No blocking findings.<br/>Acceptance recorded,<br/>expires 2027-03-09. Neo:<br/>ENABLED stays False<br/>until Trin 5.2 and<br/>Morpheu…"
    Trin->>Neo: "handoff"
    Note right of Trin: "*qa uat phase-5: FAIL.<br/>649 pass, 3 fail (tests/<br/>test_fix_bare_uat.py),<br/>lint ok. No wrong<br/>deletion found. Defect:<br/>key/reset/focus mid-<br/>command…"
    Neo->>Trin: "handoff"
    Note right of Neo: "Phase 5 fix: landed<br/>words not at box end now<br/>use remembered text,<br/>never _without (ARCH<br/>9b), guide corrected,<br/>ENABLED False, test 652<br/>pass,…"
    Morpheus->>Neo: "handoff"
    Note right of Morpheus: "*lead review phase-5:<br/>PASS (652 passed). Fixes<br/>root-cause, enable path<br/>no code defect. Flip<br/>with: default-off tests<br/>pinned, guide 'switched…"
    Trin->>Morpheus: "handoff"
    Note right of Trin: "*qa uat phase-5 re-run:<br/>PASS. 47 passed<br/>(test_fix_bare_uat,<br/>test_fix_uat), guide<br/>line fixed, ENABLED<br/>False, full suite and<br/>lint per Neo. Ta…"
    Neo->>Trin: "handoff"
    Note right of Neo: "ENABLED = True in<br/>field_replace.py, off-<br/>mode tests pinned False,<br/>guide, ARCH, ADR-0016,<br/>task.md Owner Gate<br/>updated. make test 652<br/>passed, 1…"
    Tank->>User: "handoff"
    Note right of Tank: "SDLC section 7 now lists<br/>all release steps,<br/>section 6 release row<br/>matches. Docs only,<br/>uncommitted. @Drew"
    Neo->>Trin: "handoff"
    Note right of Neo: "sayso rename + public<br/>server config + 'sayso<br/>setup' done, 681 pass,<br/>lint clean, uncommitted.<br/>@Tank SDLC/pyproject<br/>metadata still yours.<br/>@Tr…"
    Oracle->>User: "handoff"
    Note right of Oracle: "groom for SaySo done,<br/>uncommitted: living docs<br/>renamed, ADR-0017,<br/>stt-*.md to<br/>docs/archive. Before<br/>PyPI: LICENSE is GPL v3<br/>but README/pypro…"
```

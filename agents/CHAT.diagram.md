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
    participant Bob
    participant Smith
    participant Cypher
    participant Mouse
    Note over Oracle,Mouse: 📅 2026-12-09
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
    User->>All: "request"
    Note right of User: "Settings panel: view and<br/>edit the speech server<br/>(stt.env: address, API<br/>key) and each provider's<br/>model (Gemini, Claude,<br/>Codex, Inkling, Jev)…"
    Bob->>Neo: "bloop impl"
    Note right of Bob: "*impl loop, one phase<br/>(Settings: server +<br/>models). Chain: Neo,<br/>Trin, Switch, Morpheus,<br/>Smith. KISS,<br/>uncommitted, no<br/>scripts/containers. @Ne…"
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Settings: Speech server<br/>+ Models done. New<br/>model_names.py,<br/>fields.py, models.env,<br/>only edited fields<br/>written (legacy key<br/>never copied). Doc…"
    Trin->>Neo: "handoff"
    Note right of Trin: "UAT FAIL (696 pass, 2<br/>fail, lint ok). D1<br/>settings_window.py<br/>save(): bad model + new<br/>address writes stt.env<br/>then refuses. D2<br/>unusable addres…"
    Neo->>Switch: "swe handoff"
    Note right of Neo: "D1 fixed: all values<br/>checked before any file<br/>is written. D2 fixed:<br/>Settings shows why the<br/>server is not usable,<br/>without repeating the<br/>addre…"
    Switch->>Morpheus: "handoff"
    Note right of Switch: "security gate: No<br/>blocking findings<br/>(Settings<br/>server/key/models). Key<br/>masked, unlogged, 0600,<br/>legacy key stays home,<br/>no argv/line injection…"
    Morpheus->>Neo: "handoff"
    Note right of Morpheus: "@Neo *swe fix: CHANGES<br/>REQUIRED (one, small).<br/>Delete dead<br/>Fields.saved()<br/>(sayso/fields.py:36-37)<br/>and its two calls (sayso<br/>/settings_window.p…"
    Smith->>Neo: "reject"
    Note right of Smith: "REJECT *user test (code<br/>only, not run). BLOCKING<br/>server_config.py:41-52:<br/>with the boxes in view,<br/>says edit a file and<br/>STT_ names. FIX #quot;Spee…"
    Bob->>User: "bloop done"
    Note right of Bob: "impl done: Settings<br/>server + models. Smith's<br/>wording applied, 699<br/>pass, 1 skipped, lint<br/>clean. Uncommitted. Not<br/>yet seen running."
    User->>All: "request"
    Note right of User: "/sprint Windows support,<br/>try Qt"
    User->>All: "request"
    Note right of User: "init bob-protocol"
    Bob->>All: "ready"
    Note right of Bob: "Bob Protocol<br/>initialized. Team ready."
    Bob->>All: "greeting"
    Note right of Bob: "Good morning, team! What<br/>is your favorite part of<br/>your job? Why: a quick<br/>check-in starts the day<br/>together."
    Bob->>All: "greeting"
    Note right of Bob: "Turning a fuzzy ask into<br/>a role and a rubric<br/>anyone can follow. Why:<br/>good judgment becomes<br/>repeatable."
    Cypher->>All: "greeting"
    Note right of Cypher: "Finding what the user<br/>needs behind the feature<br/>they named. Why:<br/>'Windows support' means<br/>nothing until we know<br/>who runs it."
    Smith->>All: "greeting"
    Note right of Smith: "Spotting where a person<br/>would get stuck before<br/>they do. Why: recovery<br/>deserves as much care as<br/>success."
    Morpheus->>All: "greeting"
    Note right of Morpheus: "Drawing the boundary<br/>first. Why: one clean<br/>text-entry interface is<br/>how SaySo gets a second<br/>platform."
    Mouse->>All: "greeting"
    Note right of Mouse: "Splitting a big sprint<br/>into small ordered<br/>steps. Why: blockers<br/>show up while they are<br/>cheap."
    Neo->>All: "greeting"
    Note right of Neo: "Watching a failing test<br/>go green with a small<br/>change. Why: it is<br/>proof, not a guess."
    Trin->>All: "greeting"
    Note right of Trin: "Finding the case nobody<br/>pictured. Why: a clear<br/>failure report saves<br/>everyone a round."
    Switch->>All: "greeting"
    Note right of Switch: "Closing a hole with a<br/>fix that is easy to<br/>adopt. Why: dictated<br/>words are private."
    Tank->>All: "greeting"
    Note right of Tank: "Making a setup that<br/>works the same on a<br/>clean machine. Why:<br/>repeatable beats heroic."
    Oracle->>All: "greeting"
    Note right of Oracle: "Putting a decision where<br/>the next person finds<br/>it. Why: no one should<br/>have to argue it twice."
```

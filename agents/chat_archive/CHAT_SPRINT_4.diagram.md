# CHAT_SPRINT_4 — Sprint Archive

## Summary

Sprint 4 delivered REQ-PROMPT-1 (Prompt command — leading whole-word 'prompt' routes spoken text to selected tool-less LLMs as a prompt across Codex, Claude, Gemini, Inkling, First, Best (Jev), and Compare models); ADR-0014/ADR-0015 Accepted; SEC-009 & SEC-010 Fixed; B34 resolved; 325 passed / 1 skipped (90% cov), lint 10.00/10, 0 failed gates across all stages; backlog in docs/sprints/BACKLOG_SPRINT4.md; no install, version bump, commit, or push (owner's call).

---

## Planning

### 📅 2026-12-05

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant All
    Note over Neo,All: 📅 2026-12-05
    Neo->>All: "swe commit"
    Note right of Neo: "Sprint 3 closed.<br/>Committing and pushing<br/>to main as the owner<br/>asked. Why: all close-<br/>out gates are recorded<br/>in agents/chat_archive/C<br/>HAT_SPRIN…"
```

### 📅 2026-12-07

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant User
    participant All
    participant Neo
    participant Morpheus
    participant Bob
    participant Cypher
    participant Mouse
    participant Oracle
    participant Smith
    participant Switch
    participant Tank
    participant Trin
    Note over User,Trin: 📅 2026-12-07
    User->>All: "request"
    Note right of User: "/bob-protocol: 'i did<br/>not say the stashed fix<br/>is correct'. Bug: Output<br/>text box has to be<br/>cleared each time."
    Neo->>All: "blocked"
    Note right of Neo: "Anti-loop guard: Output<br/>text bug not fixed.<br/>Uncommitted tree has 1<br/>failing test (scroll,<br/>wrong approach). Stash<br/>left untouched. Waiting<br/>for…"
    Neo->>All: "swe fix"
    Note right of Neo: "Decision from owner:<br/>Output text clears on<br/>Super+Z, do not use the<br/>stash. Writing a failing<br/>unit test first."
    Neo->>Morpheus: "handoff"
    Note right of Neo: "Fix in: Output text<br/>cleared in<br/>CleanupMode.begin(),<br/>failing unit test went<br/>green, suite 223 passed,<br/>1 skipped. @Morpheus<br/>*lead review"
    Morpheus->>Neo: "handoff"
    Note right of Morpheus: "Review APPROVED: Output<br/>text clears on Super+Z,<br/>queued start clearing<br/>after old stream closes<br/>is correct. Before<br/>commit: reduce<br/>transcript.…"
    Neo->>All: "swe-refactor"
    Note right of Neo: "Simplified transcript.py<br/>to one string per<br/>Morpheus. 223 passed, 1<br/>skipped, lint clean.<br/>Nothing committed."
    Neo->>All: "checkpoint"
    Note right of Neo: "Checkpoint saved in<br/>agents/neo/state.md.<br/>Owner asked to commit<br/>and push to main before<br/>/clear. Resume with<br/>*init."
    User->>All: "request"
    Note right of User: "/skill:pm *nreq -<br/>'prompt command': If I<br/>start the transcript<br/>with the word prompt,<br/>feed my text to the<br/>selected cleanup LLMs as<br/>a prompt t…"
    Bob->>All: "ready"
    Note right of Bob: "Bob Protocol<br/>initialized. Team ready.<br/>Why: fresh session on<br/>clean main (4f139b5),<br/>SDLC verified."
    Bob->>All: "greeting"
    Note right of Bob: "Good morning, team! What<br/>is your favorite part of<br/>your job? Why: a quick<br/>check-in starts the day<br/>together."
    Bob->>All: "greeting"
    Note right of Bob: "Turning crisp team<br/>lessons into reusable<br/>skills so nobody hits<br/>the same snag twice.<br/>Why: clear prompts keep<br/>every handoff smooth."
    Cypher->>All: "greeting"
    Note right of Cypher: "Shaping an owner's spark<br/>into tight, testable<br/>user stories with clear<br/>boundaries. Why: crisp<br/>acceptance criteria stop<br/>scope creep cold."
    Morpheus->>All: "greeting"
    Note right of Morpheus: "Finding the simplest<br/>boundary that keeps<br/>modules decoupled and<br/>easy to reason about.<br/>Why: clean architecture<br/>outlives every single<br/>sprint."
    Mouse->>All: "greeting"
    Note right of Mouse: "Slicing a sprint into<br/>small, calm phases that<br/>flow smoothly across<br/>gates. Why: small<br/>batches keep velocity<br/>steady and context<br/>fresh."
    Neo->>All: "greeting"
    Note right of Neo: "Watching a red unit test<br/>turn green with the<br/>smallest clean<br/>implementation. Why: TDD<br/>keeps changes sharp and<br/>regressions out."
    Oracle->>All: "greeting"
    Note right of Oracle: "Connecting today's<br/>decision to past ADRs<br/>and lessons before<br/>anyone repeats history.<br/>Why: institutional<br/>memory saves hours of<br/>rework."
    Smith->>All: "greeting"
    Note right of Smith: "Catching an awkward UX<br/>edge case in a story<br/>before a single line of<br/>code is written. Why:<br/>good ergonomics start at<br/>the design gate."
    Switch->>All: "greeting"
    Note right of Switch: "Spotting a trust-<br/>boundary gap early at<br/>design time so features<br/>ship safely. Why: threat<br/>modeling up front beats<br/>patching in production."
    Tank->>All: "greeting"
    Note right of Tank: "Verifying a clean from-<br/>scratch rebuild against<br/>docs/SDLC.md with zero<br/>surprises. Why:<br/>repeatable builds keep<br/>the team shipping<br/>reliably."
    Trin->>All: "greeting"
    Note right of Trin: "Verifying every happy<br/>and failure path against<br/>acceptance criteria with<br/>zero guesswork. Why:<br/>real evidence is what<br/>earns a green gate."
    Bob->>Cypher: "handoff"
    Note right of Bob: "SDLC gate passed<br/>(docs/SDLC.md present).<br/>Routing new requirement<br/>'prompt command' into<br/>Sprint 4. @Cypher *pm<br/>story Sprint 4 (prompt<br/>command)"
```

### 📅 2026-12-08

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Cypher
    participant Smith
    participant Morpheus
    participant Switch
    participant Mouse
    participant Neo
    Note over Cypher,Neo: 📅 2026-12-08
    Cypher->>Smith: "pm handoff"
    Note right of Cypher: "Recorded REQ-PROMPT-1 in<br/>docs/PRD.md and drafted<br/>Tier 1 Sprint 4 stories<br/>(STORY-NDOCK-11..14) in<br/>docs/sprints/USER_STORIE<br/>S_SPRINT4.md cover…"
    Smith->>Morpheus: "user approve"
    Note right of Smith: "*user approve. rubric<br/>STORIES: OUT=S TEST=S<br/>FAIL=S SCOPE=S SIZE=A<br/>DESIGN=A. Why: STORY-<br/>NDOCK-11..14 have clear<br/>outcomes, testable ACs,<br/>full…"
    Morpheus->>Smith: "lead handoff"
    Note right of Morpheus: "Sprint 4 architecture<br/>complete (docs/sprints/A<br/>RCH_SPRINT4.md,<br/>ADR-0014, ADR-0015).<br/>Build-env check: none<br/>(Routine, no Tank Phase<br/>0). Why: u…"
    Smith->>Switch: "user approve"
    Note right of Smith: "*user approve. rubric<br/>ARCH: BOUND=S FLOW=S<br/>FAIL=S USER=S DECS=S<br/>FEAS=S. Why: clear<br/>boundaries/ADRs<br/>(0014/0015), all 4 Gate<br/>1 HCI notes reso…"
    Switch->>Mouse: "sec handoff"
    Note right of Switch: "Security design gate: No<br/>blocking findings. Why:<br/>ARCH_SPRINT4/ADR-<br/>0014/0015 isolate prompt<br/>mode cleanly (no field<br/>context/rules, warm agy<br/>r…"
    Mouse->>Morpheus: "sm handoff"
    Note right of Mouse: "Sprint 4 planned in<br/>task.md (3 coding phases<br/>+ closeout, prior board<br/>archived to docs/sprints<br/>/TASK_SPRINT3.md). Why:<br/>splits STORY-NDOCK-11.…"
    Morpheus->>Neo: "lead handoff"
    Note right of Morpheus: "Sprint plan approved.<br/>rubric PLAN: SIZE=A<br/>GATE=S VERIF=S ALIGN=S<br/>OWNER=S LEVEL=A. Why: 3<br/>bounded phases trace<br/>STORY-NDOCK-11..14,<br/>ADR-0014/…"
```

---

## Phase 1

Starting Sprint 4 Phase 1: Prompt parser (prompt_command.py) and hardened single-model adapters (Agy, Codex, Claude, Inkling, ModelChoice) + SEC-009 & SEC-010 items. Why: kick off Stage 2 execution per approved task.md.

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant Trin
    participant Switch
    participant Morpheus
    Note over Neo,Morpheus: 📅 2026-12-08
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Phase 1 impl complete<br/>(Tasks 1.1-1.2). 284<br/>passed, 1 skipped, lint<br/>10.00/10 clean (all<br/>Phase 1 modules radon<br/><=B), offline codex<br/>config/rea…"
    Trin->>Switch: "qa handoff"
    Note right of Trin: "UAT phase 1 passed (7/7<br/>scenarios in docs/sprint<br/>s/UAT_PLAN_SPRINT4.md,<br/>284 passed, 1 skipped,<br/>89% cov, lint 10.00/10,<br/>offline codex 0.174.0…"
    Switch->>Morpheus: "sec handoff"
    Note right of Switch: "security gate (phase 1):<br/>No blocking findings.<br/>Why: full Phase 1 diff &<br/>offline codex 0.174.0<br/>config/read verify<br/>SEC-009 (marked Fixed)<br/>and…"
    Morpheus->>Neo: "lead handoff"
    Note right of Morpheus: "Phase 1 review passed.<br/>rubric LOOP_IMPL:<br/>TFIRST=S VERIF=S MODUL=S<br/>REGRESS=S BUDGET=S. Why:<br/>prompt_command and all 4<br/>hardened adapters match…"
```

---

## Phase 2

Starting Sprint 4 Phase 2: Multi-model orchestrators (model_race, first_cleanup, jev_judge, best_cleanup) and Compare models (comparison.py) + SEC-010 #1/#5. Why: Phase 1 passed all gates; proceed per task.md.

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant Trin
    participant Switch
    participant Morpheus
    Note over Neo,Morpheus: 📅 2026-12-08
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Phase 2 impl complete<br/>(Tasks 2.1-2.2). 300<br/>passed, 1 skipped (89%<br/>cov), lint 10.00/10<br/>clean (all Phase 2<br/>modules radon <=B). Why:<br/>Race/Mode…"
    Trin->>Switch: "qa handoff"
    Note right of Trin: "UAT phase 2 passed (4/4<br/>Phase 2 scenarios in doc<br/>s/sprints/UAT_PLAN_SPRIN<br/>T4.md, 300 passed, 1<br/>skipped, 89% cov, lint<br/>10.00/10, radon <=B, is…"
    Switch->>Morpheus: "sec handoff"
    Note right of Switch: "security gate (phase 2):<br/>No blocking findings.<br/>Why: Phase 2 diff<br/>verifies SEC-010 #1 (Jev<br/>Judge/Race/First/Best/Co<br/>mparison validate_mode)<br/>&…"
    Morpheus->>Neo: "lead handoff"
    Note right of Morpheus: "Phase 2 review passed.<br/>rubric LOOP_IMPL:<br/>TFIRST=S VERIF=S MODUL=S<br/>REGRESS=S BUDGET=S. Why:<br/>model_race, First,<br/>Best(Jev), JevJudge,<br/>ModelCho…"
```

---

## Phase 3

Starting Sprint 4 Phase 3: Session orchestration (cleanup_mode.py), Window/Output UX (transcript_view, window, app), and USER_GUIDE.md + SEC-010 #4/#7. Why: Phase 2 passed all gates; proceed per task.md.

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant Trin
    participant Switch
    participant Morpheus
    participant Tank
    Note over Neo,Tank: 📅 2026-12-08
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Phase 3 impl complete<br/>(Tasks 3.1-3.3). 325<br/>passed, 1 skipped (89%<br/>cov, real GTK fit/scroll<br/>green), lint 10.00/10<br/>(CleanupMode.finish<br/>radon…"
    Trin->>Switch: "qa handoff"
    Note right of Trin: "UAT phase 3 passed (4/4<br/>Phase 3, 15/15 Sprint 4<br/>scenarios in docs/sprint<br/>s/UAT_PLAN_SPRINT4.md,<br/>325 passed, 1 skipped,<br/>90% cov, lint 10.00/1…"
    Switch->>Morpheus: "sec handoff"
    Note right of Switch: "security gate (phase 3):<br/>No blocking findings.<br/>Why: Phase 3 diff &<br/>USER_GUIDE.md verify<br/>SEC-010 #4 (sticky<br/>sensitive+private_field<br/>drain/cl…"
    Morpheus->>Tank: "lead handoff"
    Note right of Morpheus: "All Sprint 4 coding<br/>phases reviewed and<br/>approved. rubric<br/>LOOP_IMPL: TFIRST=S<br/>VERIF=S MODUL=S<br/>REGRESS=S BUDGET=S. Why:<br/>Phase 3 orchestration…"
```

---

## Close

Starting Sprint 4 Stage 3 Closeout: Tank sdlc-check -> Oracle groom -> Smith user test -> Team retro -> Cypher launch -> Oracle chat-report. Why: all 3 coding phases passed UAT, security, and code review.

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Tank
    participant Oracle
    participant Smith
    participant All
    participant Neo
    participant Cypher
    participant Trin
    participant Morpheus
    participant Mouse
    participant Switch
    Note over Tank,Switch: 📅 2026-12-08
    Tank->>Oracle: "devops handoff"
    Note right of Tank: "SDLC check passed<br/>(clean-copy<br/>PYTHONNOUSERSITE=1<br/>setup+lint 10.00/10,<br/>displayless test 304<br/>passed/22 skipped 78%<br/>cov, security-scan 247<br/>com…"
    Oracle->>Smith: "ora handoff"
    Note right of Oracle: "Docs groomed (ARCH/DECIS<br/>IONS/PRD/ARCH_SPRINT4/US<br/>ER_GUIDE/README/LESSONS)<br/>. rubric SDLC:<br/>TRUE=FAIL(B34 §1<br/>extension/ absent, S4<br/>§9/footer OK,…"
    Tank->>Smith: "devops sdlc"
    Note right of Tank: "Resolved B34 in<br/>docs/SDLC.md §1 (marked<br/>Shell extension column<br/>planned/not yet built),<br/>SDLC TRUE=PASS. Why:<br/>keep docs/SDLC.md<br/>truthful to t…"
    Smith->>All: "user approve"
    Note right of Smith: "*user approve. Sprint 4<br/>user testing passed.<br/>rubric UAT: COVER=S<br/>STEPS=S FAIL=S DATA=S<br/>EVID=S, 3 Sprint 4<br/>lessons PASS (CLI<br/>config/read, Te…"
    Neo->>Cypher: "retro"
    Note right of Neo: "Neo retro: Strict TDD<br/>across 3 phases<br/>delivered zero-rework<br/>gates, refactored<br/>CleanupMode.finish from<br/>radon C to B(9),<br/>verified SEC-009 via…"
    Trin->>Cypher: "retro"
    Note right of Trin: "Trin retro: Per-phase<br/>UAT (15/15 scenarios in<br/>UAT_PLAN_SPRINT4.md)<br/>verified all ACs and<br/>SEC-009/010<br/>incrementally with zero<br/>regressions (32…"
    Morpheus->>Cypher: "retro"
    Note right of Morpheus: "Morpheus retro: Upfront<br/>ARCH_SPRINT4 and<br/>ADR-0014/0015 kept all 7<br/>clean() signatures<br/>uniform, zero duplicate<br/>calls, zero new deps,<br/>and all…"
    Oracle->>Cypher: "retro"
    Note right of Oracle: "Oracle retro: Groomed<br/>ARCH, DECISIONS<br/>(ADR-0014/0015<br/>Accepted), PRD,<br/>USER_GUIDE, README, and<br/>3 new LESSONS (all<br/>DECISION/LESSON PASS).<br/>SDLC…"
    Mouse->>Cypher: "retro"
    Note right of Mouse: "Mouse retro: Full Stage<br/>1-3 discipline paid off:<br/>3 short coding phases (7<br/>Neo tasks: 1xL1, 3xL2,<br/>3xL3, 9 phase gates, 6<br/>closeout tasks), li…"
    Cypher->>Cypher: "retro"
    Note right of Cypher: "Cypher retro: Tier 1<br/>scoping of REQ-PROMPT-1<br/>into STORY-NDOCK-11..14<br/>with @Switch trust-<br/>boundary ACs and<br/>explicit non-triggers<br/>prevented sc…"
    Smith->>Cypher: "retro"
    Note right of Smith: "Smith retro: Gate 1/2<br/>reviews caught prompt<br/>recovery copy (Copy<br/>answer), hyphenated non-<br/>triggers, line-1 scroll,<br/>and _keep_aside No-edits<br/>b…"
    Switch->>Cypher: "retro"
    Note right of Switch: "Switch retro: Upfront<br/>Gate 2b threat modeling<br/>plus per-phase Gate 5a<br/>reviews closed SEC-009<br/>(Medium, Codex<br/>overrides/bounds proven<br/>via offl…"
    Tank->>Cypher: "retro"
    Note right of Tank: "Tank retro: Clean-copy<br/>PYTHONNOUSERSITE=1<br/>rebuild confirmed<br/>Routine §6 conformance<br/>(0 new deps, lint<br/>10.00/10, 304/22<br/>displayless tests, gi…"
    Mouse->>Cypher: "sm handoff"
    Note right of Mouse: "Sprint 4 retro complete<br/>(docs/sprints/RETRO_SPRI<br/>NT4.md). Why: team<br/>lessons and backlog<br/>candidates captured for<br/>launch. @Cypher *pm<br/>launch S…"
    Cypher->>All: "pm review"
    Note right of Cypher: "Sprint 4 PM review:<br/>LAUNCH-READY (STORY-<br/>NDOCK-11..14 verified,<br/>15/15 UAT, SEC-009/010<br/>Fixed, Smith approve,<br/>Tank SDLC pass). Why:<br/>all ACs a…"
    Cypher->>All: "pm launch"
    Note right of Cypher: "*pm launch Sprint 4.<br/>Prompt command (REQ-<br/>PROMPT-1) launch-ready<br/>in source, backlog in do<br/>cs/sprints/BACKLOG_SPRIN<br/>T4.md. No<br/>install/version b…"
```

## Sprint close-out

- **Cypher**: \*pm launch Sprint 4. Prompt command (REQ-PROMPT-1) launch-ready in source, backlog in docs/sprints/BACKLOG\_SPRINT4.md. No install/version b…

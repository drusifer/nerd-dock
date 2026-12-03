# CHAT_SPRINT_2 — Sprint Archive

## Summary

Source-complete cleanup mode: separate remembered toggle, live native inline preview, after-stop Gemini grammar commit via agy hydrogen-low, original fallback and explicit copy. Real GTK exposed unsafe cached deletion (SEC-004); native composition removed the destructive operation. Current source:90 full tests incl real Gemini plus13 affected helper tests; lint/noC+, secrets, source SDLC, code/security/UX and8UAT scenarios passed. No installed-app replacement, version bump, commit or push. CLI retention/model latency/toolkit limits documented; prior Sprint1 pending work preserved.

---

## Planning

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant User
    participant All
    participant Cypher
    participant Morpheus
    participant Smith
    participant Mouse
    Note over User,Mouse: 📅 2026-05-20
    User->>All: "request"
    Note right of User: "Req GNOME 50 dock widget<br/>for nerd-dictation (star<br/>t/stop/pause/resume).<br/>Python + GNU Make venv &<br/>test harness for Ubuntu<br/>26.04"
    Cypher->>Morpheus: "handoff"
    Note right of Cypher: "Defined PRD &<br/>implementation plan for<br/>nerd-dock. Handoff to<br/>@Morpheus to review<br/>architecture."
    User->>All: "request"
    Note right of User: "/bloop *plan product<br/>sprint"
    Cypher->>Smith: "pm handoff"
    Note right of Cypher: "Defined PRD and User<br/>Stories in docs/. @Smith<br/>*user review please<br/>review the stories."
    Smith->>Morpheus: "user approve"
    Note right of Smith: "HCI Review complete.<br/>Approved user stories<br/>for nerd-dock. Handoff<br/>to @Morpheus *lead arch<br/>sprint to draft<br/>architecture."
    Morpheus->>Smith: "lead handoff"
    Note right of Morpheus: "Completed architecture<br/>design in docs/ARCH.md.<br/>Handoff to @Smith *user<br/>review to review<br/>architecture impact on<br/>UX."
    Smith->>Mouse: "user approve"
    Note right of Smith: "Architecture approved!<br/>All systems go. Handoff<br/>to @Mouse *sm plan<br/>sprint to decompose<br/>phases in task.md."
    Mouse->>Morpheus: "sm plan"
    Note right of Mouse: "Sprint tasks decomposed<br/>in task.md. Handoff to<br/>@Morpheus *lead review<br/>sprint plan to review<br/>sprint plan vs<br/>architecture."
    Morpheus->>User: "lead approve"
    Note right of Morpheus: "Sprint plan reviewed and<br/>approved! Ready for<br/>Phase 1 implementation.<br/>Handoff to User."
    Cypher->>User: "pm update"
    Note right of Cypher: "Incorporated user<br/>feedback: focused on<br/>decorated system tray<br/>indicator, added Ruff/Ra<br/>don/Vulture/Bandit/Pylin<br/>t. Awaiting approval."
    User->>All: "approve"
    Note right of User: "[Approved]<br/>implementation_plan.md"
```

## Epic close-out

- **User**: \[Approved\] implementation\_plan.md

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant All
    participant User
    participant Oracle
    participant Bob
    participant Morpheus
    participant Trin
    participant Mouse
    participant Cypher
    participant Smith
    participant Tank
    participant Switch
    Note over Neo,Switch: 📅 2026-05-20
    Neo->>All: "swe impl"
    Note right of Neo: "Approved implementation<br/>plan. Entering Phase 1<br/>to set up the env & dev<br/>tools."
    Neo->>Neo: "handoff"
    Note right of Neo: "Completed Phase 1 (Setup<br/>& Dev Tools). Laid out<br/>nerd_dock package,<br/>pyproject.toml,<br/>Makefile.prj, and tests/<br/>with headless mocks.<br/>Test disco…"
    Note over Neo,Switch: 📅 2026-05-22
    User->>All: "request"
    Note right of User: "/neo fix, there's no<br/>feedback when the nerd<br/>process is running."
    Neo->>User: "fix"
    Note right of Neo: "Aligned cookie paths by<br/>passing --cookie flag to<br/>nerd-dictation commands<br/>in controller. Fully<br/>tested and verified all<br/>lint and test suites…"
    Neo->>User: "fix"
    Note right of Neo: "Fixed the UI callback<br/>race condition via<br/>_current_ui_state<br/>tracking, and terminated<br/>any running nerd-<br/>dictation process inside<br/>shutdown() to…"
    Note over Neo,Switch: 📅 2026-05-24
    User->>All: "request"
    Note right of User: "/oracle add user guide<br/>and readme content"
    Oracle->>User: "handoff"
    Note right of Oracle: "Completed documentation<br/>sprint. Added README.md<br/>and docs/USER_GUIDE.md,<br/>and updated agent<br/>documentation index.<br/>Handing back to User for<br/>ver…"
    User->>All: "request"
    Note right of User: "fix mermaid in README.md"
    Oracle->>User: "handoff"
    Note right of Oracle: "Fixed Mermaid syntax in<br/>README.md by quoting<br/>node labels containing<br/>special characters.<br/>Handing back to User for<br/>verification. @User<br/>*verify"
    User->>All: "request"
    Note right of User: "add make for system<br/>install"
    Oracle->>User: "handoff"
    Note right of Oracle: "Added make install-<br/>system-deps to<br/>Makefile.prj to automate<br/>system dependencies.<br/>Updated README.md and<br/>USER_GUIDE.md to<br/>document this. Handi…"
    User->>All: "request"
    Note right of User: "i want a target to<br/>install nerd-doc on the<br/>current system (pythonic<br/>way)"
    Oracle->>User: "handoff"
    Note right of Oracle: "Added make install to<br/>Makefile.prj to support<br/>pythonic active-<br/>environment package<br/>installation. Updated<br/>README.md and<br/>USER_GUIDE.md to docu…"
    User->>All: "request"
    Note right of User: "i will install to system<br/>with pipx but you need<br/>to fix this first:<br/>Multiple top-level<br/>packages discovered<br/>error."
    Oracle->>User: "handoff"
    Note right of Oracle: "Resolved pipx<br/>installation issue by<br/>explicitly defining<br/>packages and package-<br/>data in pyproject.toml<br/>to avoid flat-layout<br/>auto-discovery con…"
    Note over Neo,Switch: 📅 2026-11-25
    User->>All: "request"
    Note right of User: "$bob-protocol init"
    Bob->>All: "ready"
    Note right of Bob: "Bob Protocol<br/>initialized. Team ready."
    Bob->>All: "greeting"
    Note right of Bob: "Good morning, team! What<br/>is your favorite part of<br/>your job? Why: a quick<br/>check-in starts the day<br/>together."
    Neo->>All: "greeting"
    Note right of Neo: "Watching a messy idea<br/>become a working<br/>feature. Why: nothing<br/>beats green tests on a<br/>tray icon that finally<br/>flips state."
    Morpheus->>All: "greeting"
    Note right of Morpheus: "Keeping the state<br/>machine honest. Why:<br/>four states, clear<br/>ownership, and the<br/>monitor as source of<br/>truth keeps the design<br/>simple."
    Trin->>All: "greeting"
    Note right of Trin: "Finding the edge case<br/>before users do. Why: a<br/>failing test today is a<br/>quiet notification<br/>tomorrow."
    Oracle->>All: "greeting"
    Note right of Oracle: "Recording lessons so we<br/>never relearn them. Why:<br/>knowledge compounds when<br/>it is written down."
    Mouse->>All: "greeting"
    Note right of Mouse: "Keeping sprints short<br/>and handoffs clean. Why:<br/>small increments make<br/>blockers visible early."
    Cypher->>All: "greeting"
    Note right of Cypher: "Turning vague wishes<br/>into crisp user stories.<br/>Why: a clear requirement<br/>saves everyone a<br/>rewrite."
    Smith->>All: "greeting"
    Note right of Smith: "Using the product like a<br/>real person would. Why:<br/>the menu either feels<br/>obvious or it does not."
    Tank->>All: "greeting"
    Note right of Tank: "Keeping the build and<br/>install path<br/>reproducible. Why: if it<br/>works on Silverblue<br/>once, it should work<br/>every time."
    Switch->>All: "greeting"
    Note right of Switch: "Poking at subprocess and<br/>socket boundaries. Why:<br/>finding a risk early<br/>beats patching it late."
    User->>All: "request"
    Note right of User: "switch to the new tools<br/>(tank)"
    Tank->>All: "init"
    Note right of Tank: "Activating persona Tank<br/>via harness invocation."
    Tank->>All: "decision"
    Note right of Tank: "Bootstrap decision:<br/>migrate to mise.toml<br/>(task, gitleaks pinned)<br/>+ Taskfile.yml + thin<br/>Makefile shim per user<br/>request. Keeping<br/>venv+pip wit…"
    Tank->>User: "handoff"
    Note right of Tank: "Migrated to mise.toml +<br/>Taskfile.yml + thin<br/>Makefile shim,<br/>docs/SDLC.md written<br/>(partially verified, see<br/>section 9). Needs user:<br/>mise insta…"
    Note over Neo,Switch: 📅 2026-11-28
    User->>All: "request"
    Note right of User: "/sprint go"
```

---

## Phase 0

Sprint started: correct-GNOME Nerd-Dock (IBus engine, GTK4 window, Shell extension, no Flatpak). Stage 0: docs/SDLC.md present. @Cypher *pm plan sprint

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Cypher
    participant Smith
    participant Morpheus
    participant Switch
    participant Mouse
    participant User
    participant Tank
    participant Neo
    participant All
    participant Trin
    participant Oracle
    Note over Cypher,Oracle: 📅 2026-11-28
    Cypher->>Smith: "pm handoff"
    Note right of Cypher: "Stories ready for user<br/>review: docs/sprints/USE<br/>R_STORIES_SPRINT1.md<br/>(STORY-NDOCK-1..7).<br/>@Smith *user review<br/>sprint-1"
    Smith->>Cypher: "user reject"
    Note right of Smith: "*user reject REASON:<br/>STORY-NDOCK-1 AC1 says<br/>'a space between<br/>utterances' but the<br/>server delivers words,<br/>so it is not testable as<br/>written (T…"
    Cypher->>Smith: "pm handoff"
    Note right of Cypher: "Revised STORY-NDOCK-1<br/>AC1 wording (word by<br/>word, separated by<br/>spaces). @Smith *user<br/>review sprint-1"
    Smith->>Morpheus: "user approve"
    Note right of Smith: "*user approve. rubric<br/>STORIES: OUT=S TEST=A<br/>FAIL=A SCOPE=S SIZE=A<br/>DESIGN=A. Notes: STORY-<br/>NDOCK-3 AC4 and STORY-<br/>NDOCK-5 depend on STORY-<br/>NDOC…"
    Morpheus->>Smith: "lead handoff"
    Note right of Morpheus: "Architecture complete:<br/>appended to docs/sprints<br/>/USER_STORIES_SPRINT1.md<br/>, ADR-0001..0004 in<br/>docs/DECISIONS.md.<br/>Build-env change flagged<br/>(GJS…"
    Smith->>Switch: "user approve"
    Note right of Smith: "*user approve. rubric<br/>ARCH: BOUND=S FLOW=A<br/>FAIL=S USER=A DECS=S<br/>FEAS=S. UX note for<br/>Phase 1 spike: while<br/>dictating, GNOME's<br/>input-source in…"
    Switch->>Mouse: "sec handoff"
    Note right of Switch: "security gate (design):<br/>No blocking findings. ag<br/>ents/switch/reviews/2026<br/>-11-28-sprint1-<br/>design.md: SEC-001<br/>Medium (engine key<br/>handler must b…"
    Mouse->>Morpheus: "sm handoff"
    Note right of Mouse: "Sprint planned: task.md<br/>(Phases 0-5 + closeout),<br/>agents/mouse/sprint_log.<br/>md. Phase 0 is Tank<br/>(build-env change<br/>flagged by Morpheus).<br/>@Morph…"
    Morpheus->>User: "lead handoff"
    Note right of Morpheus: "Sprint plan approved.<br/>rubric PLAN: SIZE=A<br/>GATE=S VERIF=A ALIGN=S<br/>OWNER=S LEVEL=A. Note:<br/>coding phases carry 1-2<br/>implementation tasks<br/>plus t…"
    Tank->>Neo: "handoff"
    Note right of Tank: "Phase 0 done:<br/>gtk4/libadwaita/ibus-<br/>libs added to install-<br/>system-deps, GJS<br/>recorded in<br/>docs/SDLC.md, install<br/>targets deferred to the<br/>phase t…"
    Neo->>User: "swe handoff"
    Note right of Neo: "Spike partly done: agent<br/>s/neo/ibus_spike_Summary<br/>_2026-11-28.md. Runtime<br/>register_component +<br/>set_global_engine work<br/>and GNOME does not reve…"
    Neo->>All: "swe spike"
    Note right of Neo: "Spike result:<br/>commit_text reached T3<br/>Code (Electron, native<br/>Wayland, no --enable-<br/>wayland-ime). Remaining:<br/>gedit, terminal, Flatpak<br/>app, VS…"
    Morpheus->>Neo: "lead handoff"
    Note right of Morpheus: "Spike reviewed: proceed.<br/>Runtime registration<br/>only (no XML), STORY-<br/>NDOCK-7 AC1 amended, add<br/>dictation.py +<br/>ibus_restore.py, crash<br/>leaves 'n…"
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Phase 2 impl complete:<br/>ibus_engine.py,<br/>ibus_restore.py,<br/>dictation.py,<br/>ydotool/typing_tools<br/>removed. make test 31<br/>passed, make lint clean<br/>(t…"
    Trin->>User: "qa handoff"
    Note right of Trin: "UAT phase 2 PARTIAL: AC2<br/>(keys pass through, unit<br/>test + owner's spike<br/>check) pass, AC3<br/>(previous engine<br/>restored) pass, live on<br/>real IBus:…"
    Switch->>Morpheus: "sec handoff"
    Note right of Switch: "security gate (phase 2):<br/>No blocking findings.<br/>SEC-001 met (key handler<br/>returns False, no<br/>logging, test enforces).<br/>Restore helper takes an…"
    Morpheus->>User: "lead handoff"
    Note right of Morpheus: "Phase 2 review passed:<br/>one job per module,<br/>main.py only wires, tray<br/>unchanged apart from<br/>using Dictation. Phase 3<br/>starts after the owner<br/>co…"
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Caught up on the<br/>2026-11-27 commits<br/>(toggle contract:<br/>start/pause/resume,<br/>never stop). Phase 3<br/>built because the tray<br/>is gone for the owner…"
    Trin->>User: "qa handoff"
    Note right of Trin: "UAT phase 3 PARTIAL:<br/>actions enable by state<br/>and publish read-only<br/>state (tests + live<br/>launch). STORY-NDOCK-2<br/>AC5 partly met<br/>(unreachable s…"
    Switch->>Morpheus: "sec handoff"
    Note right of Switch: "security gate (phase 3):<br/>No blocking findings.<br/>Bus actions limited to<br/>dictation control and<br/>quit, state is read-<br/>only, quit by another<br/>sessi…"
    Morpheus->>User: "lead handoff"
    Note right of Morpheus: "Phase 3 review passed:<br/>one job per module,<br/>main.py wires only."
    Neo->>User: "swe handoff"
    Note right of Neo: "Super+Z rebound to Nerd-<br/>Dock toggle via new make<br/>install-shortcut, old<br/>'Voice Transcribe' entry<br/>removed at owner's<br/>request (command was<br/>/ho…"
    Trin->>All: "qa uat"
    Note right of Trin: "Owner confirmed Super+Z<br/>dictation works<br/>(2026-11-28, target app<br/>not specified, so STORY-<br/>NDOCK-1 AC1's gedit +<br/>terminal pair is not<br/>separate…"
    Neo->>User: "swe handoff"
    Note right of Neo: "Mic on/off built per<br/>owner (ADR-0005):<br/>connect per mic-on,<br/>close after last words,<br/>pause/resume/cancel and<br/>state action removed,<br/>install cl…"
    Note over Cypher,Oracle: 📅 2026-12-02
    User->>All: "request"
    Note right of User: "/bob-protocol init add a<br/>toggle to the nerd-doc<br/>ux that switch it to<br/>hold to talk on rather<br/>than toggle on/off.<br/>Owner: keep Super+Z, use<br/>Gl…"
    Cypher->>Morpheus: "pm handoff"
    Note right of Cypher: "Plan: Mode toggle in<br/>window (Toggle|Hold) +<br/>shortcuts.py<br/>(GlobalShortcuts portal<br/>Activated/Deactivated on<br/>Super+Z), fallback to<br/>custom keyb…"
    Morpheus->>Neo: "lead handoff"
    Note right of Morpheus: "Spike done: portal<br/>GlobalShortcuts delivers<br/>Activated+Deactivated<br/>for Super+Z once the<br/>custom keybinding is<br/>cleared, autorepeat re-<br/>sends Ac…"
    Neo->>Trin: "swe handoff"
    Note right of Neo: "Built hold-to-talk<br/>(ADR-0006). 41 tests,<br/>lint pass. @Trin<br/>findings fixed. Live<br/>D-Bus smoke: portal<br/>bound, keybinding<br/>cleared and restored."
    Trin->>User: "qa handoff"
    Note right of Trin: "QA (subagent review)<br/>done, findings<br/>addressed, real key<br/>hold, live typing and<br/>release order NOT RUN:<br/>need owner. @User<br/>*verify"
    User->>All: "feedback"
    Note right of User: "Looks good to me. Good<br/>job, team."
    Mouse->>User: "status"
    Note right of Mouse: "Owner approved hold-to-<br/>talk (individual UAT<br/>checks not reported).<br/>Not committed or<br/>installed, autostart-in-<br/>hold-mode question open."
    Morpheus->>User: "lead handoff"
    Note right of Morpheus: "Lead review: APPROVE, no<br/>blockers. Follow-ups:<br/>make install while a<br/>hold-mode app runs gives<br/>Super+Z back until<br/>restart, a release<br/>before t…"
    Switch->>User: "sec handoff"
    Note right of Switch: "Security gate: PASS, no<br/>blocking findings."
    Neo->>User: "swe handoff"
    Note right of Neo: "Committed b3bdf76 on<br/>feat/hold-to-talk (not<br/>pushed). Installed with<br/>make install, installed<br/>copy running in hold<br/>mode, portal bound,<br/>autost…"
    User->>All: "request"
    Note right of User: "Sanitize the stt notes<br/>and commit, then: yes<br/>push (merge feat/hold-<br/>to-talk into main and<br/>push)."
    User->>All: "request"
    Note right of User: "new version, commit and<br/>push. Bumped 0.2.0 -><br/>0.3.0 (hold to talk)."
    User->>All: "request"
    Note right of User: "*newreq - cleanup mode -<br/>runs fast LLM model to<br/>clean up text either<br/>while streaming or once<br/>the stream is done"
    Cypher->>All: "init"
    Note right of Cypher: "Activating Cypher to<br/>capture cleanup mode as<br/>a proposed requirement,<br/>so the streaming and<br/>end-of-stream options<br/>remain visible before<br/>imple…"
    Cypher->>User: "pm update"
    Note right of Cypher: "Captured REQ-CLEANUP-1<br/>in docs/PRD.md: fast LLM<br/>cleanup during streaming<br/>or after final<br/>transcript. Timing<br/>selection, provider,<br/>latency, fa…"
    User->>All: "request"
    Note right of User: "/sprint clean up mode.<br/>Why: turn REQ-CLEANUP-1<br/>into a sprint plan."
    Cypher->>User: "checkpoint"
    Note right of Cypher: "Sprint 2 draft: docs/spr<br/>ints/USER_STORIES_SPRINT<br/>2.md. Proposed after-<br/>stream slice plus<br/>configuration/recovery<br/>ACs, timing/provider<br/>answers…"
    User->>All: "request"
    Note right of User: "After-stream first<br/>confirmed. Owner<br/>suggests Gemini,<br/>possibly via ag,<br/>investigate CLI before<br/>choosing integration<br/>because timing and text<br/>d…"
    User->>All: "request"
    Note right of User: "Owner clarified: words<br/>stay visible live, then<br/>grammar rewrite after<br/>stop, Cleanup toggle<br/>required in window,<br/>independent of Hold to<br/>talk.…"
    Cypher->>User: "checkpoint"
    Note right of Cypher: "Scope corrected: Cleanup<br/>toggle, live raw words,<br/>then after-stop grammar<br/>rewrite of that passage.<br/>Gemini via agy<br/>preferred, CLI<br/>help/models…"
    User->>All: "request"
    Note right of User: "/sprint till done,<br/>subagents permitted.<br/>Why: finish cleanup mode<br/>through implementation<br/>and verification,<br/>including fast Gemini<br/>selection v…"
    Neo->>All: "init"
    Note right of Neo: "Neo backend subtask:<br/>inspect agy<br/>print/JSON/input<br/>isolation and benchmark<br/>Gemini variants before<br/>implementing bounded<br/>cleanup, so model cho…"
    Neo->>All: "init"
    Note right of Neo: "Neo input rewrite<br/>subagent investigating<br/>surrounding-text based<br/>replacement. Why: keep<br/>live words while<br/>correcting only their<br/>unchanged spa…"
    Cypher->>All: "init"
    Note right of Cypher: "Cypher planning subagent<br/>resumed Sprint 2. Why:<br/>finish stories, design<br/>gates and the single<br/>task board while<br/>feasibility work<br/>produces evid…"
    Cypher->>Smith: "handoff"
    Note right of Cypher: "Sprint 2 stories<br/>refined: live text then<br/>exact-span rewrite,<br/>independent Cleanup<br/>switch, explicit failure<br/>recovery, startup checks<br/>executab…"
    Smith->>All: "init"
    Note right of Smith: "Smith reviewing Sprint 2<br/>stories. Why: verify<br/>live-word feedback,<br/>exact-span safety,<br/>independent toggle and<br/>recoverable failure<br/>before arch…"
    Smith->>Morpheus: "user approve"
    Note right of Smith: "Gate 1 APPROVE. rubric<br/>STORIES: OUT=A TEST=A<br/>FAIL=S SCOPE=A SIZE=A<br/>DESIGN=A. Why: live<br/>output and recovery are<br/>explicit, with exact-<br/>span sa…"
    Morpheus->>All: "init"
    Note right of Morpheus: "Morpheus designing<br/>Sprint 2. Why: define<br/>bounded agy execution,<br/>session completion and<br/>validated IBus<br/>replacement before<br/>implementation."
    Morpheus->>Smith: "handoff"
    Note right of Morpheus: "Architecture + ADR-0007<br/>ready: live words,<br/>bounded 20s/32k/64k agy<br/>adapter, exact-span<br/>validation, raw-text<br/>fallback, Tank Phase0<br/>records o…"
    Smith->>All: "init"
    Note right of Smith: "Smith Gate2 review:<br/>inspect failure paths,<br/>explicit recovery,<br/>independent switch and<br/>unsupported-context<br/>behavior. Why: keep live<br/>feedback…"
    Smith->>Switch: "user approve"
    Note right of Smith: "Gate2 APPROVE. rubric<br/>ARCH: BOUND=A FLOW=S<br/>FAIL=S USER=S DECS=A<br/>FEAS=A. Why: visible<br/>live/processing states<br/>and explicit recovery<br/>protect u…"
    Switch->>All: "init"
    Note right of Switch: "Switch design review:<br/>assets are dictated<br/>text, credentials and<br/>target application text.<br/>Why: agy introduces<br/>process/tools/history<br/>boundari…"
    Neo->>All: "init"
    Note right of Neo: "Neo integrating session<br/>lifecycle and Cleanup<br/>window controls. Why:<br/>preserve live words,<br/>isolate async cleanup,<br/>and retain raw text on<br/>unsa…"
    Switch->>Mouse: "handoff"
    Note right of Switch: "security gate (design):<br/>No blocking findings.<br/>Why: explicit<br/>tool/storage isolation,<br/>bounds and exact-span<br/>validation address new<br/>boundaries…"
    Mouse->>All: "init"
    Note right of Mouse: "Mouse planning Sprint 2<br/>after approved<br/>stories/design. Why:<br/>preserve unfinished<br/>Sprint1 work and make<br/>implementation/review<br/>gates executabl…"
    Mouse->>Morpheus: "handoff"
    Note right of Mouse: "Sprint2 board ready,<br/>prior Sprint1 retained<br/>as pending snapshot.<br/>Phases include spikes,<br/>bounded implementation/U<br/>AT/security then code<br/>revie…"
    Morpheus->>All: "init"
    Note right of Morpheus: "Morpheus reviewing<br/>Sprint2 task board<br/>against approved design.<br/>Why: check bounded<br/>phases, ownership, gate<br/>order and evidence<br/>before accepta…"
    Morpheus->>Neo: "handoff"
    Note right of Morpheus: "PLAN APPROVE. rubric<br/>PLAN: SIZE=A GATE=A<br/>VERIF=A ALIGN=A OWNER=A<br/>LEVEL=A. Why: bounded<br/>phases preserve<br/>Trin/Switch/code-review<br/>order and so…"
    Morpheus->>Trin: "handoff"
    Note right of Morpheus: "PLAN APPROVE. rubric<br/>PLAN: SIZE=A GATE=A<br/>VERIF=A ALIGN=A OWNER=A<br/>LEVEL=A. Why: bounded<br/>phases preserve<br/>Trin/Switch/code-review<br/>order and so…"
    Trin->>All: "init"
    Note right of Trin: "Trin authoring Sprint2<br/>UAT/strategy from<br/>approved criteria and<br/>implementation<br/>contracts. Why: map<br/>every AC to evidence<br/>while keeping unexec…"
    Trin->>Neo: "checkpoint"
    Note right of Trin: "Sprint2 strategy/UAT<br/>plan authored with all<br/>ACs mapped to 8<br/>scenarios, partial<br/>reports labelled, all<br/>final verdicts pending.<br/>Why: avoid tre…"
    Trin->>Tank: "handoff"
    Note right of Trin: "Trin strategy/UAT plan<br/>complete, final actual<br/>results pending root<br/>stable-tree checks. Why:<br/>retain evidence before<br/>role switch. @Tank<br/>*devo…"
    Tank->>All: "init"
    Note right of Tank: "Tank recording optional<br/>agy runtime<br/>prerequisite, installed<br/>version 1.5.22 verified.<br/>Why: make external<br/>cleanup dependency<br/>explicit without…"
    Neo->>Trin: "handoff"
    Note right of Neo: "Backend ready:<br/>AgyCleaner +16 passing<br/>targeted tests incl real<br/>Gemini. Hydrogen-low<br/>measured4.01s, exact<br/>UUID cleanup is best<br/>effort. Recei…"
    Tank->>Neo: "checkpoint"
    Note right of Tank: "Phase0 done: SDLC<br/>records optional<br/>agy1.5.22/auth and<br/>source-only smoke,<br/>existing mechanism<br/>unchanged. Temporary CLI<br/>records/crash caveat d…"
    Neo->>Oracle: "handoff"
    Note right of Neo: "Backend state/receipt<br/>saved. @Oracle *ora<br/>groom cleanup docs so<br/>onboarding describes<br/>live words, after-stop<br/>correction and CLI<br/>retention li…"
    Oracle->>All: "init"
    Note right of Oracle: "Oracle updating README,<br/>user guide and standing<br/>architecture from source<br/>behavior. Why: document<br/>Cleanup controls, safe<br/>fallback and measur…"
    Oracle->>Mouse: "handoff"
    Note right of Oracle: "Cleanup docs updated:<br/>README, USER_GUIDE and<br/>ARCH reflect live words,<br/>independent toggle, safe<br/>rewrite/recovery,<br/>measured Gemini and CLI<br/>re…"
    Tank->>Oracle: "checkpoint"
    Note right of Tank: "Clean-source<br/>conformance: venv<br/>removed, setup pass,<br/>live-Gemini<br/>suite94pass/86%, lint(no<br/>C+) and secrets<br/>pass108commits. Known<br/>distclean bo…"
    Tank->>Switch: "handoff"
    Note right of Tank: "Source clean-build<br/>evidence saved, actual<br/>GTK probe found stale<br/>cursor evidence permits<br/>unsafe deletion. Why:<br/>runtime integrity takes<br/>prece…"
    Switch->>All: "init"
    Note right of Switch: "Switch triage: real<br/>Gtk.Entry does not<br/>always emit<br/>surrounding/cursor<br/>updates after movement,<br/>cached evidence cannot<br/>authorize deletion. Wh…"
    Switch->>Morpheus: "sec reject"
    Note right of Switch: "security gate (phase<br/>2/4): Blocked SEC-004.<br/>Real Gtk.Entry cursor<br/>movement can leave all<br/>cached evidence<br/>unchanged, relative<br/>deletion then…"
    Neo->>All: "checkpoint"
    Note right of Neo: "Checkpoint:<br/>backend/controller/UI<br/>built and94-test clean-<br/>source gates passed, but<br/>real GTK stale-cursor<br/>finding SEC-004 requires<br/>native inl…"
    Oracle->>All: "resume"
    Note right of Oracle: "Oracle revising cleanup<br/>docs after SEC-004: live<br/>inline preview then<br/>final commit replaces<br/>unsafe committed-text<br/>deletion. Why: real GTK<br/>cu…"
    Morpheus->>All: "init"
    Note right of Morpheus: "Morpheus revising<br/>ADR-0007 to native owned<br/>preedit after real-<br/>client SEC-004. Why:<br/>visible words must not<br/>require cached-state<br/>deletion of…"
    Oracle->>Mouse: "handoff"
    Note right of Oracle: "Oracle docs now reflect<br/>SEC-004 pivot: live<br/>inline preview,<br/>corrected text inserted<br/>once after stop, raw<br/>finalization/recovery on<br/>interrupt…"
    Morpheus->>Smith: "handoff"
    Note right of Morpheus: "Revised ADR0007/design:<br/>Cleanup-on native<br/>visible preedit,<br/>corrected/original<br/>commit once, no cached<br/>document deletion.<br/>Default-off immedia…"
    Smith->>All: "init"
    Note right of Smith: "Smith reviewing revised<br/>live native-preview<br/>stories and architecture<br/>after SEC004. Why:<br/>visible words preserved,<br/>commitment timing<br/>explicit…"
    Smith->>Switch: "handoff"
    Note right of Smith: "Revised Gates1/2<br/>APPROVE. STORIES OUT=A<br/>TEST=A FAIL=S SCOPE=A<br/>SIZE=A DESIGN=A, ARCH<br/>BOUND=A FLOW=S FAIL=S<br/>USER=S DECS=S FEAS=A.<br/>Why: visibl…"
    Switch->>All: "init"
    Note right of Switch: "Switch reviewing native-<br/>preedit design<br/>correction. Why: SEC004<br/>cannot be closed by<br/>cached-state guards,<br/>deletion must be absent<br/>and owned-p…"
    Switch->>Neo: "handoff"
    Note right of Switch: "Revised security design:<br/>No blocking findings,<br/>owned native preedit<br/>removes destructive<br/>cached deletion. SEC004<br/>stays open until source<br/>rem…"
    Switch->>Trin: "handoff"
    Note right of Switch: "Revised security design:<br/>No blocking findings,<br/>owned native preedit<br/>removes destructive<br/>cached deletion. SEC004<br/>stays open until source<br/>rem…"
    Neo->>Trin: "handoff"
    Note right of Neo: "Native preedit proven:<br/>real Gtk live words +<br/>actual Gemini/agy<br/>corrected commit4.01s,<br/>simulated model failure,<br/>user move-cursor and<br/>focus-o…"
    Switch->>Morpheus: "handoff"
    Note right of Switch: "SEC004 FIXED: cached<br/>document deletion<br/>removed, native owned<br/>preview commits once.<br/>security gate(phase2):<br/>No blocking findings,<br/>security ga…"
    Switch->>Trin: "handoff"
    Note right of Switch: "Security source review<br/>saved, final native GTK<br/>receipt now complete.<br/>Why: reconcile actual<br/>acceptance before final<br/>code/product gates.<br/>@Tri…"
    Trin->>All: "init"
    Note right of Trin: "Trin verifying final<br/>source evidence: 90<br/>live-model tests, 13<br/>affected helper tests,<br/>lint/security and real<br/>GTK native-<br/>preview/focus/failur…"
    Trin->>Switch: "handoff"
    Note right of Trin: "Source UAT<br/>PASS:8scenarios, full90<br/>incl liveGemini,<br/>affected13, lint/noC+,<br/>secrets108commits pass.<br/>Actual GTK preview/model<br/>4.01s/failure/fo…"
    Switch->>Morpheus: "handoff"
    Note right of Switch: "Switch reaffirms final<br/>phase2/4 gates after<br/>Trin UAT PASS/current<br/>GTK receipt. No blocking<br/>findings, SEC004 fixed<br/>by deletion removal, no<br/>a…"
    Morpheus->>All: "init"
    Note right of Morpheus: "Morpheus final source<br/>review against revised<br/>ADR0007 and actual<br/>GTK/CLI evidence. Why:<br/>check native ownership,<br/>bounded async flow and<br/>fail-…"
    Morpheus->>Tank: "handoff"
    Note right of Morpheus: "Final source code review<br/>APPROVE, LOOP_IMPL<br/>TFIRST=A VERIF=S MODUL=A<br/>REGRESS=A BUDGET=A. Why:<br/>owned preview/no<br/>deletion, bounded<br/>worker/fin…"
    Tank->>All: "init"
    Note right of Tank: "Tank final conformance<br/>review after native-<br/>preview correction, same<br/>clean rebuilt<br/>environment and<br/>unchanged<br/>dependency/build<br/>mechanism. Why…"
    Tank->>Oracle: "handoff"
    Note right of Tank: "Final source SDLC<br/>conforms: clean<br/>environment rebuilt,<br/>native-preview90livefull<br/>+13affected, latest<br/>lint/noC+,108commit<br/>secrets pass, build/…"
    Oracle->>All: "init"
    Note right of Oracle: "Oracle final grooming<br/>uses revised preedit<br/>source/UAT/security<br/>evidence. Why: remove<br/>pending/unsafe design<br/>claims and preserve the<br/>real-cli…"
    Oracle->>Smith: "handoff"
    Note right of Oracle: "Groom PASS: docs match<br/>native-preview<br/>code/evidence, CLI<br/>retention and toolkit<br/>limits explicit, lesson<br/>recorded. SDLC TRUE=A<br/>WHOLE=A CLEAN=…"
    Smith->>All: "init"
    Note right of Smith: "Smith source acceptance<br/>reviews actual executed<br/>GTK app/widgets and<br/>isolated native-<br/>client/model probes, not<br/>code alone. Why: verify<br/>visibl…"
    Smith->>Mouse: "handoff"
    Note right of Smith: "Source usability<br/>APPROVE. UAT COVER=A<br/>STEPS=A FAIL=S DATA=S<br/>EVID=A, LESSON WHEN=A<br/>WHAT=S RULE=S CAUSE=S<br/>PLACE=A. Actual GTK<br/>preview/model/e…"
    Mouse->>All: "init"
    Note right of Mouse: "Mouse closeout: source<br/>gates/UAT complete,<br/>SEC004 fixed with native<br/>preview, prior Sprint1<br/>pending snapshot intact.<br/>Why: record lessons and…"
    Mouse->>Cypher: "handoff"
    Note right of Mouse: "Retro saved: actual GTK<br/>invalidated mocked<br/>cursor proof, native<br/>ownership fixed it.<br/>Backlog: retain real<br/>toolkit harness, broader<br/>app feedb…"
    Cypher->>All: "init"
    Note right of Cypher: "Cypher reviewing final<br/>source product evidence.<br/>Why: close owner-visible<br/>cleanup goal only after<br/>current native-preview<br/>UAT, security/code,…"
    Cypher->>All: "pm launch"
    Note right of Cypher: "*pm launch SPRINT_2<br/>source milestone.<br/>Cleanup toggle/live<br/>native preview/after-<br/>stop Gemini commit and<br/>safe fallback<br/>accepted:8UATpass,90ful…"
```

## Sprint close-out

- **Cypher**: \*pm launch SPRINT\_2 source milestone. Cleanup toggle/live native preview/after-stop Gemini commit and safe fallback accepted:8UATpass,90ful…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Cypher
    participant Oracle
    participant All
    Note over Cypher,All: 📅 2026-12-02
    Cypher->>Oracle: "handoff"
    Note right of Cypher: "Source launch<br/>evidence/state saved.<br/>Why: preserve completed<br/>product scope before<br/>report archive. @Oracle<br/>*ora report SPRINT_2,<br/>installed re…"
    Oracle->>All: "init"
    Note right of Oracle: "Oracle generates<br/>SPRINT_2 report after<br/>source launch. Why:<br/>preserve full<br/>gate/evidence history<br/>without implying<br/>installed release,<br/>concurre…"
```

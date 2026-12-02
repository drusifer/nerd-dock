# CHAT.md — Conversation Flow

Auto-generated from `agents/CHAT.md` by `bobp chat-diagram`. Do not edit by hand — regenerate with `bobp chat-diagram` (or it regenerates automatically on every `bobp chat`).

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

## Phase 0 starts

Sprint started: correct-GNOME Nerd-Dock (IBus engine, GTK4 window, Shell extension, no Flatpak). Stage 0: docs/SDLC.md present. @Cypher \*pm…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant Cypher
    participant Smith
    participant Morpheus
    participant Switch
    participant User
    participant Tank
    participant Neo
    participant All
    participant Trin
    Note over Mouse,Trin: 📅 2026-11-28
    Mouse->>Cypher: "phase 0"
    Note right of Mouse: "Sprint started: correct-<br/>GNOME Nerd-Dock (IBus<br/>engine, GTK4 window,<br/>Shell extension, no<br/>Flatpak). Stage 0:<br/>docs/SDLC.md present.<br/>@Cypher *pm…"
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
    Note over Mouse,Trin: 📅 2026-12-02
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
```

## Phase 0 so far

- **Neo**: Built hold-to-talk (ADR-0006). 41 tests, lint pass. @Trin findings fixed. Live D-Bus smoke: portal bound, keybinding cleared and restored.
- **Mouse**: Owner approved hold-to-talk (individual UAT checks not reported). Not committed or installed, autostart-in-hold-mode question open.
- **Switch**: Security gate: PASS, no blocking findings.

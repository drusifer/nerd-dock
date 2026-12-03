# Sprint 1 Task Board: Nerd-Dock the GNOME way

> Historical pending snapshot preserved on 2026-12-02 before Sprint 2 began.
> Unchecked items remain unverified/deferred; this snapshot does not close Sprint 1.
> The active single execution board is root `task.md`.

*   **Goal**: Dictation runs as a native GNOME app. Words are committed through an IBus engine, controlled from a libadwaita window, a shortcut and a Quick Settings extension, with notifications and background status. The AppIndicator tray and `ydotool` are removed.
*   **Tier**: Tier 1 (Major)
*   **Branch**: `main` (per `docs/SDLC.md`: no branch unless the user asks; agents commit only when asked)
*   **Status**: Phases 0–3 built; simplified 2026-11-28 to mic on/off (ADR-0005). Phases 4 and 5 not scheduled. Awaiting owner voice check of the on/off build, then closeout.
*   **Stories / architecture**: `docs/sprints/USER_STORIES_SPRINT1.md`; ADRs in `docs/DECISIONS.md`; design security review in `agents/switch/reviews/2026-11-28-sprint1-design.md`

---

## Stage 0: SDLC Gate (Blocker)

- [x] **Task 0.1:** Verify `docs/SDLC.md` exists and is current. (*Owner: Mouse | Trace: N/A — sprint gate | Verification: `test -f docs/SDLC.md`*)

---

## Sprint Execution Phases

Complexity levels follow the template definitions (L1 bounded … L4 systemic).

### Phase 0: Build Environment
*Phase goal: the toolbox can build, test and install the new stack.*
- [x] **Task 0.2 (L2):** Add `gtk4`, `libadwaita` and `ibus-libs` to `install-system-deps`, and record GJS as a second language in `docs/SDLC.md`. Install targets are added in the phase that creates their files (IBus component: Phase 2, desktop file: Phase 3, `extension-install`: Phase 5). Old packages are removed in the phase that deletes the code using them (`ydotool`: Phase 2; `gtk3`, ayatana, `libnotify`: Phase 3). (*Owner: Tank | Trace: ARCH §7, STORY-NDOCK-7 | Verification: `make install-system-deps && make setup && make test && make lint`*)

### Phase 1: Spike — prove IBus and portals on GNOME 51
*Phase goal: answer the open questions before building on them.*
- [x] **Task 1.1 (L3):** Spike, reported to `agents/neo/ibus_spike_Summary_2026-11-28.md`. Answer each of these:
  - Engine registration (component XML location, system or per-user, or runtime `register_component`), and whether the engine appears in Settings.
  - Automatic switching to the engine and restoring the previous source, including what the input-source indicator shows.
  - `commit_text` into gedit, a terminal, a Flatpak app and VS Code (`--enable-wayland-ime`).
  - GlobalShortcuts.
  - Background portal for a host app.

  (*Owner: Neo | Trace: Open Questions 1–2, ARCH §8 | Verification: spike report exists and answers each listed question with observed evidence*)
- [x] **Task 1.2 (L2):** Review the spike; amend the architecture or this board; drop STORY-NDOCK-5 if the Background portal is unsupported. (*Owner: Morpheus | Trace: ADR-0001/0002 | Verification: decision posted in `agents/CHAT.md`; board updated*)

### Phase 2: IBus text entry (STORY-NDOCK-1)
*Phase goal: recognised words are committed through the engine, and `ydotool` is gone.*
- [x] **Task 2.1 (L3):** TDD `ibus_engine.py`:
  - register, activate, restore, commit;
  - a pass-through key handler with a no-logging test (SEC-001);
  - wire `StreamingSTT.type_text` through `GLib.idle_add`;
  - delete `typing_tools.py`, its tests and docs (refactor-technique sweep).

  (*Owner: Neo | Trace: STORY-NDOCK-1, ADR-0001, SEC-001 | Verification: `make test && make lint`*)
- [ ] **Task 2.2 (L2):** UAT STORY-NDOCK-1 AC1–5 on the desktop. *AC2–AC5 checked 2026-11-28; AC1 (spoken words in gedit and a terminal) needs the owner.* (*Owner: Trin | Trace: STORY-NDOCK-1 | Verification: UAT verdict and evidence in `agents/CHAT.md`*)
- [x] **Task 2.3 (L2):** Security review of the Phase 2 diff against SEC-001. (*Owner: Switch | Trace: SEC-001 | Verification: `security gate (phase 2): ...` in `agents/CHAT.md`*)
- [x] **Task 2.4 (L2):** Code review. (*Owner: Morpheus | Trace: ADR-0001 | Verification: review result in `agents/CHAT.md`*)

### Phase 3: App window and notifications (STORY-NDOCK-2, STORY-NDOCK-6)
*Phase goal: every control lives in a GNOME window, and the tray is gone.*
- [x] **Task 3.1 (L3):** TDD `app.py` (actions including stateful `state`, poll, `hold()`, uniqueness) and `window.py`. Add the desktop file. Delete `ui_indicator.py` and AppIndicator; rewrite `tests/test_ui.py`. Thin `main.py`. (*Owner: Neo | Trace: STORY-NDOCK-2, ADR-0003, ADR-0004 | Verification: `make test && make lint`*)
- [x] **Task 3.2 (L1):** `Gio.Notification` for start, pause, stop and errors, with no transcript text. (*Owner: Neo | Trace: STORY-NDOCK-6 | Verification: `make test`*)
- [ ] **Task 3.3 (L2):** UAT STORY-NDOCK-2 AC1–6 and STORY-NDOCK-6 AC1–3. (*Owner: Trin | Trace: STORY-NDOCK-2, STORY-NDOCK-6 | Verification: UAT verdict in `agents/CHAT.md`*)
- [x] **Task 3.4 (L1):** Security review (bus actions per SEC-002). (*Owner: Switch | Trace: SEC-002 | Verification: `security gate (phase 3): ...` in `agents/CHAT.md`*)
- [x] **Task 3.5 (L2):** Code review. (*Owner: Morpheus | Trace: ADR-0003/0004 | Verification: review result in `agents/CHAT.md`*)

### Phase 4: Shortcut and background status (STORY-NDOCK-4, STORY-NDOCK-5)
*Phase goal: toggle from anywhere; GNOME shows the running state.*
- [ ] **Task 4.1 (L2):** TDD `shortcuts.py` (GlobalShortcuts) and `background.py` (host Registry, RequestBackground, SetStatus), each disabled gracefully when unsupported. (*Owner: Neo | Trace: STORY-NDOCK-4, STORY-NDOCK-5 | Verification: `make test && make lint`*)
- [ ] **Task 4.2 (L2):** UAT STORY-NDOCK-4 and STORY-NDOCK-5. (*Owner: Trin | Trace: STORY-NDOCK-4/5 | Verification: UAT verdict in `agents/CHAT.md`*)
- [ ] **Task 4.3 (L1):** Security review (quick pass unless the portal scope changed). (*Owner: Switch | Trace: N/A — quick pass | Verification: `security gate (phase 4): ...` in `agents/CHAT.md`*)
- [ ] **Task 4.4 (L1):** Code review. (*Owner: Morpheus | Trace: ARCH §3 | Verification: review result in `agents/CHAT.md`*)

### Phase 5: Shell extension (STORY-NDOCK-3)
*Phase goal: the live microphone is visible and togglable from the top bar.*
- [ ] **Task 5.1 (L2):** `extension/nerd-dock@drusifer.github.io/` (`metadata.json` shell-version 51, `extension.js` with `SystemIndicator` + `QuickToggle` over `org.gtk.Actions`, launch when not running). (*Owner: Neo | Trace: STORY-NDOCK-3, ADR-0004, SEC-003 | Verification: `make extension-install` and `gnome-extensions info nerd-dock@drusifer.github.io` shows ENABLED*)
- [ ] **Task 5.2 (L2):** UAT STORY-NDOCK-3 AC1–4. (*Owner: Trin | Trace: STORY-NDOCK-3 | Verification: UAT verdict in `agents/CHAT.md`*)
- [ ] **Task 5.3 (L2):** Security review of the extension (SEC-003). (*Owner: Switch | Trace: SEC-003 | Verification: `security gate (phase 5): ...` in `agents/CHAT.md`*)
- [ ] **Task 5.4 (L1):** Code review. (*Owner: Morpheus | Trace: ADR-0004 | Verification: review result in `agents/CHAT.md`*)

---

## Stage 3: Sprint Closeout

- [ ] **Task C.1:** SDLC conformance check, including STORY-NDOCK-7 AC1–3 (fresh install, idempotent re-run, missing-package message). (*Owner: Tank | Trace: STORY-NDOCK-7 | Verification: `make distclean && make install && make test`*)
- [ ] **Task C.2:** Fold the sprint architecture into `docs/ARCH.md`; update `docs/USER_GUIDE.md` (input source, shortcut, extension, Chromium/Electron limit) and README; archive lessons. (*Owner: Oracle | Trace: N/A — closeout | Verification: `bobp chat-report --moniker SPRINT_1 --summary "..."`*)
- [ ] **Task C.3:** End-to-end usability test of all stories. (*Owner: Smith | Trace: STORY-NDOCK-1..7 | Verification: Smith acceptance verdict in `agents/CHAT.md`*)
- [ ] **Task C.4:** Retrospective and backlog grooming. (*Owner: Mouse | Trace: N/A — closeout | Verification: retro posted in `agents/CHAT.md`*)
- [ ] **Task C.5:** Launch decision. (*Owner: Cypher | Trace: N/A — release decision | Verification: launch decision in `agents/CHAT.md`*)

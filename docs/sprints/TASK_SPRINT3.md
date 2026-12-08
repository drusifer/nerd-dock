# Sprint 3 close record: cleanup choices (2026-12-05)

Written at close, not planned in advance. The work was owner-driven and iterative.
**Sprint Stage 1 was not run:** no Sprint 3 stories, Smith Gate 1 or 2, architecture
gate, Switch design gate before implementation, Mouse plan or Morpheus plan review.
No per-phase reviews or complexity levels either. ADR-0008..0013 were recorded after
implementation, and Switch's `security gate (design)` line was posted at close-out.

## Delivered

- Selectable cleanup models (Codex by default, Claude, Gemini, Inkling), `Best (Jev)`
  and `First`, with per-model checkboxes.
- **Compare models** boxes with diffs, copy buttons and Jev scores; field text as context.
- One ranked cleanup rubric with spoken punctuation; `names.txt` for proper nouns.
- Hold-to-talk release also reported by the input method; status sounds, mic level
  meter and name, faster stop.
- Unreadable names or model switches are reported, not guessed around (not yet true
  of the saved model choice: B1).
- Sentence-by-sentence cleanup was added and then removed (ADR-0012).

## Close-out gates

- [x] Trin UAT: FAIL (D1), then PASS. 202 tests passed, 1 skipped; lint passed.
- [x] Switch: no blocking findings; Low SEC-005..008. Reviewed before Neo's fixes.
- [x] Morpheus: changes requested, then APPROVE of M1, M2 and SEC-005.
- [x] Neo: close-out blockers fixed.
- [x] Tank `sdlc-check`: conforms.
- [x] Oracle groom, including M3/SEC-006 wording (no Morpheus or Switch re-check recorded).
- [x] Smith: APPROVE from code, tests, docs and the owner's report; **not a live test**.
- [x] Mouse retro: `docs/sprints/RETRO_SPRINT3.md`; `agents/mouse/sprint_log.md`.

## Not done

- [ ] Commit and push (owner asked; not done when this was written).
- [ ] Cypher `*pm launch` and priorities (B1, B38, B39).
- [ ] Oracle `*ora report SPRINT_3` after launch.
- [ ] Oracle SDLC rubric TRUE=FAIL: SDLC section 1 describes a missing extension (B34).
- [ ] Smith's `dictated-musing` lesson FAIL: no re-check recorded.

**Open work:** `docs/sprints/BACKLOG_SPRINT3.md` (unscheduled).

---

# Sprint 2 Task Board: Cleanup mode

- **Goal:** Show dictated words in a native live inline preview with Cleanup on,
  then commit corrected grammar after stopping through measured Gemini/`agy`.
  Cleanup off retains immediate committed words. Add a separate
  remembered Cleanup switch; preserve raw text whenever cleanup/replacement fails.
- **Tier:** Tier 1 — CLI/service and asynchronous input-context boundaries.
- **Branch:** `main`; no commit, push, version bump or installed-app replacement requested.
- **Status:** Complete — source milestone launched; installed application and git/release actions unchanged.
- **Stories / design:** `docs/sprints/USER_STORIES_SPRINT2.md`, ADR-0007.
- **Prior sprint:** `docs/sprints/TASK_SPRINT1_PENDING_SNAPSHOT.md` preserves
  unfinished Sprint 1 items as pending, not completed or silently discarded.
- **Levels:** L1 bounded artifact; L2 connected files/known behavior;
  L3 cross-boundary flow or external contract. No task requires L4 scope.
- **Plan review:** Morpheus APPROVE, `rubric PLAN: SIZE=A GATE=A VERIF=A
  ALIGN=A OWNER=A LEVEL=A` (2026-12-02). Reviews are separate bounded phases
  so every coding increment still follows Trin → Switch → Morpheus.

## Stage 0: SDLC gate

- [x] **0.1 (L1)** Verify existing SDLC and git/release policy. **Owner:** Mouse.
  **Trace:** sprint governance. **Verification:** `docs/SDLC.md` read; build and
  branch policies applied; existing test/lint/security targets remain unchanged.
- [x] **0.2 (L2)** Story/design reviews. **Owner:** Morpheus. **Trace:** STORIES,
  ARCH and security design gate. **Verification:** Smith Gate 1/Gate 2 and Switch
  design verdicts in `agents/CHAT.md` and sprint design-review report.

## Phase 0 — Optional runtime prerequisite (`*spike`)

- [x] **P0.1 (L2)** Record `agy` runtime/auth requirements and source-only smoke
  workflow; verify existing build mechanism. No download/installation or new
  language/package manager. **Owner:** Tank. **Trace:** architecture §7.
  **Verification:** SDLC records optional prerequisite, installed `agy --help`
  contract and `agy models` discovery; no credential material committed.
  **Evidence:** Tank documented optional runtime and verified agy 1.5.22;
  Makefile/Taskfile/mise inspected unchanged, 2026-12-02. Full closeout still pending.

## Phase 1 — Prove external contracts (`*spike`)

- [x] **P1.1 (L3)** Measure available Gemini cleanup models on synthetic text;
  validate structured stdin/output, permission denial and cleanup of this feature's
  own CLI records. **Owner:** Neo. **Trace:** NDOCK-9 AC6, architecture §5–6.
  **Verification:** `agents/neo/agy_spike.md` records commands/options, timings,
  output quality and actual storage limits; no unsupported no-history claim.
- [x] **P1.2 (L3)** Prove IBus native-preview ownership and safe finalization using
  synthetic data. **Owner:** Neo. **Trace:** NDOCK-9 AC2, NDOCK-10 AC3.
  **Verification:** `agents/neo/input_rewrite_spike.md`; cached document deletion
  rejected by SEC-004, prove native preedit and exactly-once commit in actual GTK.
- [x] **P1.3 (L2)** Review findings; reconcile executable contracts and limitations
  with architecture before acceptance. **Owner:** Morpheus. **Trace:** ADR-0007.
  **Verification:** finding review in CHAT.md; supported behavior documented;
  no automatic rewrite where safe validation cannot be proved.

## Phase 2 — Implement cleanup adapter and safe entry (`*impl`)

- [x] **P2.1 (L3)** Tests first, then bounded `AgyCleaner` and token-scoped IBus
  live preedit/cleaned commit/original finalization. Remove document deletion
  entirely to fix SEC-004. **Owner:** Neo. **Trace:** NDOCK-9, NDOCK-10;
  ADR-0007. **Verification:** `bobp make test ARGS="-k 'cleanup or passage'"`
  red/green evidence and real-binary/IBus findings from Phase 1.
- [x] **P2.2 (L2)** Verify adapter and entry criteria, including invalid results,
  bounds/timeouts, focus/private contexts and exactly-once native preview finalization.
  **Owner:** Trin. **Trace:** NDOCK-9 AC2/3/6; NDOCK-10 AC1/3/5/6.
  **Verification:** targeted test evidence and UAT matrix results; do not rerun
  unchanged tests solely to duplicate a count.
- [x] **P2.3 (L3)** Security review of the adapter/IBus diff after Trin verification.
  **Owner:** Switch. **Trace:** design threat model. **Verification:**
  `security gate (phase 2): ...` with permission/storage/process and exact-span evidence.

## Phase 3 — Adapter/entry review gate (`*review`)

- [x] **P3.1 (L2)** Review boundedness, ownership and verified contract limitations.
  **Owner:** Morpheus. **Trace:** ADR-0007. **Verification:** explicit phase-2
  code-review verdict after Trin and Switch; no integration acceptance before pass.

## Phase 4 — Session orchestration and window toggle (`*impl`)

- [x] **P4.1 (L3)** Tests first, then remembered Cleanup preference, per-session
  snapshots/events, final flush before one cleanup, independent action/switch,
  visible processing and original/cleaned recovery with explicit Copy cleaned.
  **Owner:** Neo. **Trace:** NDOCK-8..10. **Verification:**
  `bobp make test ARGS="-k 'cleanup_mode or actions or window or dictation'"`,
  then existing full test/lint gates after integration stabilizes.
- [x] **P4.2 (L3)** Verify restart/pref-save failures, both mic controls, final words,
  empty/oversized input, rapid new sessions, late results, shutdown and recovery.
  **Owner:** Trin. **Trace:** all ACs, UAT plan. **Verification:** deterministic
  integration tests and actual window action probes; record any missing live coverage.
- [x] **P4.3 (L3)** Security review after integration UAT. **Owner:** Switch.
  **Trace:** design report. **Verification:** `bobp make security-scan` plus actual
  diff and CLI/IBus evidence; `security gate (phase 4): ...` in CHAT.md.

## Phase 5 — Integration review gate (`*review`)

- [x] **P5.1 (L2)** Review callbacks/main-thread ownership, bounded latest job/result,
  recovery text exposure, settings isolation and default-off compatibility.
  **Owner:** Morpheus. **Trace:** ADR-0007. **Verification:** explicit final code
  review verdict after Trin/Switch; no open blocking findings.

## Phase 6 — Source acceptance (`*uat`)

- [x] **P6.1 (L3)** Run the actual source window with synthetic GTK/IBus text,
  preserve prefix/suffix, verify live words then after-stop correction, focus/edit
  refusal and explicit recovery/clipboard behavior. **Owner:** Smith.
  **Trace:** NDOCK-8..10. **Verification:** command/expected/actual/verdict probes
  in `docs/sprints/UAT_PLAN_SPRINT2.md`; label synthetic/real-service boundaries.
- [x] **P6.2 (L2)** Reconcile every AC to tests/live evidence; list actual tested
  applications and any remaining manual checks without claiming universality.
  **Owner:** Trin. **Trace:** all ACs. **Verification:** complete UAT results table.

## Stage 3: Sprint closeout

- [x] **C1 (L2)** `*devops sdlc-check`: inspect final manifests/tooling/targets,
  clean-source rebuild/test/lint/security evidence and optional runtime guidance.
  **Owner:** Tank. **Trace:** SDLC §10. **Verification:** existing
  `bobp make setup`, `bobp make test`, `bobp make lint`, `bobp make security-scan`
  results plus documented conformance gaps. Do not install/restart the user's app
  without release authorization merely to satisfy a generic closeout example.
  **Evidence:** 2026-12-02 Tank: venv removal confirmed despite known bobp
  deleted-log wrapper error; fresh setup passed; current native-preview real-model
  suite90pass,13affected after helper extraction,3 deprecation warnings,86%; lint/no C+ and security-scan
  (108 commits/no leaks) passed. No installed-app/OS-bootstrap claim.
- [x] **C2 (L2)** Groom user guide/README/architecture and preserve model timing,
  supported-context and CLI-retention limitations. **Owner:** Oracle.
  **Trace:** documentation closeout. **Verification:** docs match code and evidence;
  post-launch chat report only after an actual launch verdict.
- [x] **C3 (L2)** Decide source usability acceptance from live probes and remaining
  limitations. **Owner:** Smith. **Trace:** NDOCK-8..10. **Verification:** explicit
  acceptance/rejection; missing required live checks keep acceptance pending.

## Final closeout

- [x] **C4 (L1)** Record retrospective and backlog follow-ups. **Owner:** Mouse.
  **Trace:** sprint governance. **Verification:** CHAT.md retro and sprint_log entry.
- [x] **C5 (L2)** Product verdict from AC/quality/security/SDLC evidence; separately
  state commit/push/install/release status. **Owner:** Cypher. **Trace:** NDOCK-8..10.
  **Verification:** `pm launch` only if all required gates/ACs pass; otherwise
  `pm hold` names exact missing evidence, with no false completion claim.
  **Evidence:** Cypher `pm launch SPRINT_2 source milestone`,2026-12-02;
  final UAT8PASS,SEC004fixed,security/code/SDLC/UX clear. No installed release.

## Source evidence and retrospective

Final records: `docs/sprints/UAT_PLAN_SPRINT2.md` (8PASS),
`agents/switch/reviews/2026-12-02-sprint2-implementation.md` (phase2/4 clear,
SEC-004 fixed), `agents/morpheus/sprint2_code_review.md` (APPROVE),
`agents/smith/sprint2_acceptance.md` (source APPROVE), and the model/native GTK
receipts in `agents/neo/`. These supersede the withdrawn cached-delete experiment.

| Domain | What we learned / next action |
|---|---|
| Product / Cypher | Ask about visible output separately from commitment timing; user needed live feedback, not unsafe document rewriting |
| Engineering / Neo | Keep CLI/controller/input ownership separate; finalization and stale-result tests are essential |
| Quality / Trin | Real GTK exposed a flaw despite passing mocks; retain an isolated toolkit probe when this lifecycle changes |
| Architecture / Morpheus | Native ownership removes the unsafe operation rather than adding stale-cache guards |
| Security / Switch | Tool denial and CLI storage need actual binary evidence; never infer them from a prompt |
| Knowledge / Oracle | Preserve rejected findings and current limitations so old success probes cannot be mistaken for shipped guarantees |
| Coordination / Mouse | Short phase/review gates helped isolate the pivot; post phase markers at entry next time for cleaner automated reports |
| UX / Smith | Explain inline-preview commitment and preserve explicit copying/user control |

Follow-up backlog: reusable isolated native-preview regression harness; broader
terminal/Electron compatibility feedback after installation; revalidate `agy`
contracts when CLI version changes. No follow-up is presented as required missing
source behavior or a completed installed-app test.

# Quality & UAT Strategy: Nerd-Dock cleanup mode

- **Lead SDET:** Trin
- **Status:** Active strategy; execution/acceptance results tracked separately
- **Updated:** 2026-12-02
- **Environments:** existing developer venv in Fedora toolbox, owner desktop
  session for isolated source GTK/IBus probes, installed `agy` with synthetic data.

## 1. Principles

Use deterministic session and boundary tests for race/failure behavior. Keep real
service probes explicit and synthetic; do not make ordinary tests depend on login,
network, a microphone, user documents or a display. A mocked tool contract cannot
establish that the installed CLI actually honors its flags or permissions.

## 2. Levels and boundaries

| Level | Risk covered | Invocation / evidence |
|---|---|---|
| Unit | Saved preference, session identity, final-word ordering, stale/empty/overflow handling and native-preview ownership/finalization | `bobp make test ARGS="-k 'cleanup or passage'"` |
| Integration | Stream stop/queued final words, cleanup state/action/window, subprocess limits/kill and structured output | Existing test target with selected files; isolated fake CLI and Gtk window fixtures |
| Real external contract | Available model, cleanup quality/latency, tool denial, CLI local records and actual IBus messages | Explicit opt-in synthetic `agy` probe and dedicated IBus InputContext; record commands and limits in spike reports |
| Source acceptance | Real window controls, visible native preview followed by corrected/original commit, focus-safe finalization and explicit copy | `docs/sprints/UAT_PLAN_SPRINT2.md`; actual GTK field/IBus probe, no install/restart of user's app |

No fixed unit/integration proportions are useful here. Asynchronous stale results
and wrong-field rewriting have higher impact than a happy-path mock count.
Separate real D-Bus contract evidence from real GTK application evidence and from
manual gedit/terminal/Electron compatibility; do not infer the latter from mocks.

## 3. Ownership

Use `.agents/skills/swe/SKILL.md` for TDD and implementation,
`.agents/skills/qa/SKILL.md` for verification,
`.agents/skills/sec/SKILL.md` for security review,
`.agents/skills/user/SKILL.md` for actual usability acceptance and
`.agents/skills/lead/SKILL.md` for architecture/code review.

## 4. Existing gates

| Gate | Command | Pass condition |
|---|---|---|
| Tests | `bobp make test` | No failures; opt-in network/display skips explicitly reported |
| Static checks | `bobp make lint` | Existing ruff/radon/vulture/bandit/duplicate-code pipeline exits zero |
| Secrets | `bobp make security-scan` | Git-aware gitleaks exits zero; no accepted secret finding |

Run focused tests after changes and full gates once the integration stabilizes.
Do not repeat an unchanged suite simply to have another persona claim execution;
verify preserved output and actual coverage, then run new probes for uncovered
risks. The current SDLC has no CI and no locked dependency-audit target; do not
invent passing results for absent mechanisms.

## 5. Fixtures and privacy

Every configuration path and subprocess scratch directory belongs to `tmp_path`
or a temporary workspace. No test changes real mic preferences, desktop shortcut,
user clipboard or active document. Real model probes use synthetic sentences.
The only allowed CLI cleanup targets this feature's identified conversation IDs;
never clear global history or broad user-data directories. Document crash residue
and service retention limits. Store no credentials or real transcripts in evidence.

## 6. Triage and acceptance

Follow the anti-loop protocol in `.agents/skills/bob-protocol/SKILL.md`: report
the exact failed command/scenario and smallest fix, consult Oracle before a third
failed iteration. Correctness defects route to Neo, ambiguity to Cypher, design
failures to Morpheus and security findings to Switch. Trin evidence and Switch
clearance precede Morpheus code review; Smith's live acceptance precedes product
launch. A missing required desktop probe remains pending rather than a pass.

Strategy self-check: PYRAMID=A REALITY=S GATES=A TRIAGE=A ROLES=A.

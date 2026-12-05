# Sprint log

## Sprint 3: Cleanup choices (close-out reviews done 2026-12-05)

- Owner-driven and iterative. Stage 1 planning gates were not run; no stories, sized
  tasks or phase markers, so no velocity figure.
- Delivered: selectable cleanup models, Best (Jev), First, comparison boxes, shared
  rubric and names list, hold release fix, audio/mic feedback, fail-loud read errors.
- Close-out: Trin FAIL then PASS (202 pass, 1 skip; lint); Switch no blocking findings;
  Morpheus changes requested then approved; Tank conforms; Oracle groom; Smith
  APPROVE without a live test.
- Retro: `docs/sprints/RETRO_SPRINT3.md`. Backlog: `docs/sprints/BACKLOG_SPRINT3.md`.
- Pending when written: commit/push, Cypher launch, Oracle chat report.

## Sprint 2: Cleanup mode (source completed 2026-12-02)

- Delivered separate remembered Cleanup switch; live native inline preview;
  after-stop Gemini/agy grammar commit; original-text fallback and explicit copy.
- Measured hydrogen-low short sample4.01s; not an SLA. Actual final GTK/controller/
  model/failure/focus/navigation probes passed. Full source90tests plus13affected
  post-extraction, lint/noC+, secrets and source SDLC conformance passed.
- SEC-004 rejected cached-span deletion. Native composition ownership removed
  document deletion; final security/code/UX gates approved. No risk accepted.
- Prior Sprint 1 incomplete board preserved in pending snapshot. Current root
  task.md remains the single active execution record.
- Retrospective/backlog in task.md: preserve real toolkit probes; distinguish live
  visibility from commitment; explicit CLI permission/storage proof; phase markers
  should be posted at phase entry rather than reconstructed afterward.
- No install/restart/version bump/commit/push. These are separate owner actions.

## Sprint 1: Nerd-Dock the GNOME way (planned 2026-11-28)

| Phase | Owner | Scope | Stories |
|---|---|---|---|
| 0 | Tank | Build env: GTK 4, libadwaita, IBus typelib, extension tooling; drop ayatana, ydotool; install targets; SDLC | NDOCK-7 |
| 1 | Neo → Morpheus | Spike: IBus registration, switching, commit targets, GlobalShortcuts, Background portal | Open questions |
| 2 | Neo → Trin → Switch → Morpheus | IBus engine; delete `typing_tools.py` | NDOCK-1 |
| 3 | Neo → Trin → Switch → Morpheus | App + window + notifications; delete tray | NDOCK-2, NDOCK-6 |
| 4 | Neo → Trin → Switch → Morpheus | Shortcut + background status | NDOCK-4, NDOCK-5 |
| 5 | Neo → Trin → Switch → Morpheus | Shell extension | NDOCK-3 |
| Close | Tank, Oracle, Smith, Mouse, Cypher | SDLC check, docs, UAT, retro, launch | NDOCK-7 |

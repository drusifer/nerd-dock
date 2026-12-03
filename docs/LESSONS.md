# Engineering lessons

## [2026-12-02] Own native composition instead of deleting from cached cursor proof

> **Tags:** #InputMethods #GTK #Morpheus #Trin

### Context

Cleanup mode needed visible dictated words followed by a grammatically corrected
passage. The first design committed words immediately and tried to validate their
span from IBus surrounding-text/cursor snapshots before a delayed native delete.

### Observation and Cause

Mocked snapshots and a protocol client passed, but actual Gtk.Entry could move
its cursor without refreshing surrounding text or the engine cursor-location
hook. Equality against a cached expected snapshot did not establish the client's
current deletion location. The destructive operation therefore remained unsafe.

### Rule

When delivering delayed text changes through an input method, do not treat cached
surrounding text as authority to delete application text. Prefer native ownership
of the visible composition and a single corrected/original commit. Verify the
real toolkit's reset/focus behavior and exactly-once fallback before acceptance.
Keep live visibility and commitment timing explicit in the user interface.

### Evidence and Scope

- **References:** ADR-0007; SEC-004; `agents/neo/input_rewrite_spike.md`;
  `docs/sprints/UAT_PLAN_SPRINT2.md`.
- **Applies when:** asynchronous IME processing or replacing an implementation
  behind a mocked text-entry contract. Arbitrary programmatic cursor movement
  retains toolkit-native composition semantics; universal app behavior is not
  inferred from one client.

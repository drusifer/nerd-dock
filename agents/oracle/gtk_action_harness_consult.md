# Consult: Native GTK action test differs between isolated and aggregate runs

- **Date:** 2026-12-02
- **Owners:** Oracle (evidence), Morpheus (test boundary recommendation)
- **Scope:** `tests/test_cleanup_window.py` native Cleanup SwitchRow integration
  scenario; no application change proposed by this consult.

## Observed evidence

The actual SwitchRow activation and production Cleanup setting work in an
independent process. All four window cases pass when scoped. The aggregate suite
twice reports the Cleanup action remaining false, while 121 other cases pass.
Replacing a fixed animation delay with map/idle/state notifications did not cure
the aggregate failure. Lifecycle tests plus this scenario also pass together, so
the narrower claim that lifecycle tests alone cause the issue is not established.

The aggregate failure therefore establishes test-context sensitivity, not an
identified production action defect or a proven single upstream GTK cause. Root
added mapped/active/remote/registered/shutdown/enabled diagnostics to help identify
any more precise cause. No assertion should be relaxed or bypassed.

## Architectural recommendation

Use a bounded fresh child process for this native GTK/application action
integration scenario. Preserve actual SwitchRow activation, registered application
action state, independent Hold setting, persisted preference and missing-CLI
refusal assertions. Prefer a complete native application lifecycle inside that
probe; other unit/widget scenarios can keep their existing fixtures.

This makes the test's process-global GTK/GApplication boundary match production
and prevents unrelated aggregate-suite state from entering it. It is a different
fixture boundary supported by the passing isolated run, not a blind third wait
adjustment or a claim that the exact contaminating global has been found. Keep a
strict subprocess timeout and propagate child assertion output as test failure.

## Verification and limit

Root should run the unchanged-behavior isolated probe plus aggregate suite through
the normal test target. A passing child does not permit ignoring a failing parent
gate. If diagnostics reveal a smaller direct fixture error, prefer that fix.
No feature code, model, sound behavior or build dependency changes are required.

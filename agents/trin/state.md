# Trin State

## Context
- Settings phase (server + models in Settings, `*bloop impl`, 2026-12-09), uncommitted on `main` over `1409e5c`.

## Current Task
- `*qa uat` Settings server+models: FAIL. 696 passed, 2 failed (the two repros below), 1 skipped, lint ok. Window tests ran (display available).
- D1 `settings_window.py:139` save(): bad model + new address writes stt.env, then refuses. Repro `test_a_refused_save_writes_nothing_at_all`.
- D2 `settings_window.py:58`: unusable address in stt.env shows empty Address box, no message; line is not wiped. Repro `test_an_unusable_address_in_the_file_is_not_silently_hidden`.
- Checked OK: legacy key not copied, unreadable files kept, blank model, changed model applies next request, real typesafe_sdk 0.7.6 `system_one` takes `model`.
- Not gating: edited `export NAME=` line loses `export`, moves to end; Save always rewrites names.txt (pre-existing).

## Next Steps
- Re-run `bobp make test` after @Neo *swe fix; then @Switch *sec review.

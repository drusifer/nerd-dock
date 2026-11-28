---
name: refactor-technique
description: How to refactor well - direction, moves, and the cleanup sweep after a change. Use whenever code is restructured, a feature or file is removed or replaced, or a module looks stale, oversized or smelly; and with the *refactor loop and *swe refactor.
---

Technique for structural change: which way to move code, which moves to use, and how to clean up after a change.

TLDR:
    Priorities: less code > more code, organized > disorganized, well factored > smelly.
    Direction: toward separation. Split and extract; each module has one job; callers get thinner.
    Merging or inlining files is almost always wrong. One caller is not duplication.
    Less code comes from deleting (dead code, duplicated logic, speculative generality), never from merging concerns.
    After removing or replacing anything, run the sweep (section 3) in the same change.

# Refactoring Technique (`refactor-technique`)

## Relationship to other skills

- The `refactor` loop owns the **process**: Two Hats, a green baseline, test parity, review. This skill owns the **technique** used inside it.
- It also applies outside that loop: cleanup after a feature change is part of the change, not a separate project.

## 1. Direction: toward separation

Every refactoring should leave the code with:

- **One job per module.** You can state each module's purpose in one sentence, and its docstring says exactly that.
- **Thin callers.** Entry points such as `main.py` wire things together and do little else. Detail lives in the module that owns it.
- **One home per fact.** A constant, default, rule or piece of logic is defined once (DRY). DRY is about knowledge, not file count.

When a change seems to call for combining things, the better move is nearly always to give the code a clearer home, not to merge homes.

## 2. Moves

Prefer these (Fowler's names):

| Move | Use when |
|---|---|
| Remove Dead Code | Nothing calls it any more. Delete it, its tests and its docs. |
| Move Function / Move Field | Code sits in a module whose job it is not. Move it to the owner. |
| Extract Function | A function does two things, or a block needs a comment to explain it. |
| Extract Module / Extract Class | A file holds two concerns, or one concern has grown large. |
| Split Phase | One function both parses and acts, or both computes and presents. |
| Rename | A name or docstring no longer says what the thing does. |
| Change Function Declaration | A parameter is never varied by any caller. Remove the parameter. |

Use with care:

| Move | Rule |
|---|---|
| Inline Function | Only a trivial pass-through, within the same file. |
| Inline Module / merge files | Almost never. If you think it is right, propose it and wait for approval. |

"It only has one caller" is never a reason to inline. A focused module with one caller is healthy.

## 3. The sweep: after removing or replacing anything

When a feature, file, option or code path goes away, check what it leaves behind, in this order:

1. **Dead code.** Find what only the removed code used: functions, attributes, constants, parameters, tests, docs and entry points. Delete it. `make lint` runs vulture, which helps, but also search for the removed names yourself.
2. **Untrue text.** Fix docstrings, comments, help text and docs that describe what is no longer there.
3. **Misplaced code.** If a module's purpose changed, move related code *into* it so it owns its whole concern, and move out what no longer belongs.
4. **Grown callers.** If a caller got bigger, extract the new detail into the module that owns it.

## 4. Smells and the move that fixes them

| Smell | Move |
|---|---|
| Long Function | Extract Function, Split Phase |
| Large Module | Extract Module along the concerns it mixes |
| Divergent Change (one module edited for unrelated reasons) | Extract Module per reason |
| Shotgun Surgery (one change edits many modules) | Move Function so the concern has one home |
| Feature Envy | Move Function to the module whose data it uses |
| Duplicated Code | Extract Function into the module that owns the concept |
| Speculative Generality (unused options, parameters, hooks) | Remove Dead Code, Change Function Declaration |
| Stale docstring or name | Rename |

## 5. Mechanics

- Make one move at a time. Each step preserves behavior, and the tests pass after each step (`make test`).
- Keep structural moves and behavior changes apart (Two Hats). Note any bugs you find instead of fixing them mid-refactor.
- `make lint` must pass. It covers dead code (vulture), complexity (radon) and duplication (pylint).
- When you report the change, list each move by name, for example "Removed dead `words` counter; moved `--stt-url` into `options.py`".

## 6. Worked example (nerd-dock, 2026-11-28)

Deleting the experimental `stream_cli.py` left `options.py` with one caller, `main.py`, and a docstring about options "shared with the headless client". `--stt-url` was still declared in `main.py`.

- **Right:** run the sweep. Delete the dead `words` counter that only the CLI read. Make `options.py` own every CLI option by moving `--stt-url` into it, and fix its docstring. `main.py` gets thinner.
- **Wrong** (what actually happened): fold `options.py` into `main.py` because it had one caller. That bloated the entry point and mixed two concerns.

## 7. Review rubric (`REFACTOR_TECHNIQUE`)

Use alongside `LOOP_REFACTOR` at review. Verdict line: `rubric REFACTOR_TECHNIQUE: DIRECT=L SWEEP=L LESS=L MOVES=L`

| Code | Weak (W) | Acceptable (A) | Strong (S) |
|---|---|---|---|
| `DIRECT` | Files merged or modules inlined; callers grew; a module now mixes concerns | Every module has one job; callers no thinner, no fatter | Callers got thinner; each concern has exactly one home |
| `SWEEP` | Dead code, stale docs or orphaned tests left behind | Dead code and untrue text removed | Also moved misplaced code into its owner |
| `LESS` | Code shrank by combining concerns, or grew without reason | Net code is the same or less, through deletion | Removed dead code, duplication and unused parameters |
| `MOVES` | Big-bang rewrite; moves not named | Small named moves, tests green throughout | Each move reported by name; easy to revert one at a time |

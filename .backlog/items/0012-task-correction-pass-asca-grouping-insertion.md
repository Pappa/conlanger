Type: task
Status: resolved
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Flag, correct or hold out insertions whose output is a class of sound.

## Problem Statement

ASCA cannot insert a class letter or a bare feature matrix. It reports this only when a word matches the rule environment, so five of the six affected rules show as `OK` in the inventory.

## Description

Apply the policy in [0011](0011-decision-asca-grouping-insertion.md): add a static check to validate, report the affected rules in the inventory summary, correct Cherokee-∅ and hold out the other five.

An insertion has a **class output** when any inserted element is a class letter (with or without modifiers, such as `V:[+long]`) or a bare feature matrix. A named segment with modifiers, such as `a:[+long]`, is not a class output. Nor is a reference to a captured segment.

## Acceptance Criteria

- [x] Validate marks an insertion with a class output `FAILED` with failure class `incomplete_matrix`, even when no probe word matches the environment. Tests cover a class letter, a modified class letter, a bare matrix, a named segment and a modified named segment.
- [x] `validate_rules` writes a `## Unspecified insertions` section in `rule-inventory-summary.md`. It lists each rule held out with the reason `inserted segment unspecified` and each rule the check fails, with its `rule_id` and `ok` value. It shows `_(none)_` when there are no such rules. The file is not edited by hand.
- [x] Cherokee-∅ is corrected to three optional outputs, `aː`, `iː` and `ʌ̃ː`, each with the high rising tone, in environment `C_#`. All three are `OK`. The source says the vowel is "usually" one of these; the correction `reason` records that.
- [x] Cypriot-Arabic-∅, Hidatsa-∅, Ofo-∅, Tutelo-∅ and Basque-∅_7 are `SKIPPED` with the reason `inserted segment unspecified`.
- [x] The commented-out Cypriot-Arabic-∅ entry in `config/parser/index_corrections.yml` is removed.
- [x] [validate.md](../../docs/system/validate.md) describes the check and the new summary section.
- [x] The inventory is regenerated and the change in `OK`, `FAILED` and `SKIPPED` counts is recorded in **Answer**.
- [x] **`Status: resolved`**; sync plan table; `uv run check` ([backlog.md](../../docs/agents/backlog.md) § Closing a backlog item).

## Answer

Validate fails any insertion with a class output before running ASCA ([insertion_output.py](../../src/conlanger/validate/insertion_output.py)). Cherokee-∅ is corrected to three optional outputs, and the other five rules are held out. No rule fails the check in the regenerated inventory.

| Count (rows) | Before | After |
|--------------|-------:|------:|
| `OK` | 9242 | 9240 |
| `FAILED` | 178 | 177 |
| `SKIPPED` | 63 | 68 |
| Total | 9483 | 9485 |

- `OK`: five false or replaced rows leave (Cherokee-∅ and the four held out that showed `OK`) and three Cherokee-∅ alternatives arrive.
- `FAILED`: Cypriot-Arabic-∅ moves to `SKIPPED`.
- Total: Cherokee-∅ is now three rows instead of one.

## Comments

Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Delete the unused ASCA guess sampler and its data, and make `validate_asca_body` the only whole-rule ASCA check.

## Problem Statement

`sample_asca_guess_fixtures` guesses ASCA versions of 500 random index rules and records whether ASCA accepts them. `compile_rules` and `validate_rules` now measure this for every rule. The only test that reads the results counts the rows.

The script is also the only caller of `validate_asca` in `src`. `validate_rules` calls `validate_asca_body`, but the docs and the inventory summary say it uses `validate_asca`. Maintainers have to keep unused code working, and the docs point them to the wrong function.

## Description

### Delete the sampler and its data

- `src/conlanger/scripts/sample_asca_guess_fixtures.py`, its command in `pyproject.toml`, and `tests/conlanger/scripts/test_sample_asca_guess_fixtures.py`.
- `tests/fixtures/sound_change_rules.csv` and `tests/fixtures/sound_change_rules.asca_guess_seed.txt`. The CSV also holds 100 older `html_extract` rows, which no test reads. Delete them too; git history keeps them.
- `test_fixture_asca_guess_count` and `_FIXTURE_CSV` in `tests/conlanger/appliers/test_asca.py`.

`tests/conlanger/tools/test_index_pipeline.py` has a comment that names the CSV. Keep the test cases and reword the comment.

### Remove `validate_asca`

- Delete `validate_asca` and `_active_rule_changes` from `src/conlanger/appliers/asca.py`.
- In `test_asca.py`, test the same ASCA behaviour through `validate_asca_body`: errors, timeouts, choice of binary, and probe words. Delete `test_validate_asca_rejects_inactive_rules`, which covers only removed code.
- Six test files in `tests/conlanger/compile/tools/asca/` compile a section and check that ASCA accepts it. Give them one shared test helper that renders the series and calls `validate_asca_body`. The helper must fail if the series has no active rule. Otherwise a test could pass on a file that holds only comments.

### Correct the text that names removed code

- In `docs/`, replace or remove each mention of `validate_asca`, `_active_rule_changes`, and the sampler. In `docs/system/validate.md`, also remove `validate_asca_syntax`, which does not exist.
- In `summarize_inventory`, name `validate_asca_body` as the checker. Replace the note "Inventory runs per index rule via `DiachronicSeries` + `validate_asca`" with one that says each compiled target in `asca_rules.yml` is validated.
- Regenerate `diagnostics/inventory/rule-inventory-summary.md` with `uv run validate_rules --field-isolation`. The committed summary includes the field isolation section, which is missing without that option.

## Notes

- This ticket does not block [0080](0080-task-package-layout-and-names.md) or [0081](0081-task-docs-and-adr-cleanup.md), and they do not block it. Doing it first leaves them less to move and rewrite.
- Keep `validate_asca_part`, `run_asca`, and `load_legacy_document`: other code uses them.

## Acceptance Criteria

1. The sampler script, its command, its test file, and the two fixture files do not exist.
2. A whole-word search for `validate_asca`, `validate_asca_syntax`, `_active_rule_changes`, `sample_asca_guess_fixtures`, and `asca_guess` finds nothing in `src`, `tests`, `docs`, `notebooks`, `diagnostics`, and `pyproject.toml`.
3. Tests of `validate_asca_body` cover ASCA errors, timeouts, choice of binary, and probe words.
4. The six compile test files use one shared helper, and a test shows that the helper fails for a series with no active rule.
5. In `diagnostics/inventory/`, `rule-inventory-summary.md` changes only in the checker line and the inventory note. The success, error, and skipped CSVs are unchanged.
6. `uv run check` passes.

## Out of scope

- Changing how `validate_asca_body` checks a rule.
- Moving or renaming other code (0080).
- Other documentation corrections (0081).

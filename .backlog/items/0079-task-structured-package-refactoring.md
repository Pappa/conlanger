Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Remove unused code, duplicate code, and readers for old file formats, without changing output.

## Problem Statement

The typed parser was built beside the legacy parser and became the only parser in [0074](0074-task-structured-sot-cutover-and-delete-legacy-parse.md). Duplicate and unused code remains from that period, along with readers for file formats that nothing writes any more. Maintainers have to read and test code that has no effect.

## Description

This is the first of three refactoring tickets. It removes code before [0080](0080-task-package-layout-and-names.md) moves the rest.

### Merge duplicates

- `FeatureMapping`: `utils/mappings.py` and `structured/config/models.py`.
- `section_index_prefixes`: `utils/series.py` and `structured/parse/overlays.py`. `ParserConfig.resolved_section_mappings` repeats the same logic. Keep the shared copy in `utils/series.py`.
- `_load_yaml_dict` and `_load_feature_mappings`: `scripts/config_loaders.py` and `structured/config/loaders.py`.
- The feature rename logic in `structured/render/feature_names.py` and `utils/mappings.py`.
- The `_rewrite_outside_brackets` loop in five modules under `compile/tools/asca/`: `prenasal_prefix`, `voice_prerequisite_diacritics`, `segment_diacritics`, `pharyngealized_marks`, and `dot_affricate`.
- `_merge_matrix_inners` in `utils/input_stage_matrix.py` and `_merge_feature_matrix_inners` in `compile/tools/asca/env_exception_feature_matrices.py`.
- `_alt_idx_key` and `_step_idx_key` in `tools/index_inventory.py`.

### Remove code that only tests use

- `structured`: `CompilerConfigStub`, `load_compiler_config_stub` and its private helpers, `load_manual_mappings`, `is_surface_parseable`.
- `utils/series.py`: the token checks (`is_*_token`) and their patterns.
- `tools/index_inventory.py`: `validate_index_rule_with_targets`, `iter_index_rule_inventory_bundles`, `iter_inventory_with_field_isolation`, `write_validation_csv`, `top_error_tokens`, `section_all_ok_stats`, `section_skip_stats`, `SKIPPED_FAILURE_CLASSES`.
- `tools/compiled_rule_shape.py`: `target_rule_line`, `AlternativeItem`.
- `tools/inventory_targets.py`: `series_for_alternative`.
- `compile`: `env_exception_input_to_string`, `expand_parallel_output_null_branches`, `_column_branch_pairs`.

Delete tests that cover only removed code. If a test covers behaviour that is still live, point it at the live function instead.

### Remove readers for old formats

- `asca_rules.yml` schema v1, v2, and v3, including string rule rows. Accept v4 only. This leaves nothing in `tools/compiled_target_serde.py`, so delete it.
- Numeric and boolean `ok` / `whole_ok` values in inventory CSVs. Accept `OK`, `FAILED`, and `SKIPPED` only.

### Remove leftovers

- `_rewrite_legacy_whole_in_syllable_host_matrix` in `compile/tools/asca/syllable_position.py`. It changed nothing in a full validate-profile compile on 2026-12-23.
- `diagnostics/parity-deviation-ledger.yml`. First copy its six approved entries into [0076](0076-task-structured-parity-residual-diffs.md).

## Notes

- Keep `compile_asca_rule_fields`: 18 test files use it.
- Keep `load_structured_rule` and `dump_structured_rule`: tests use them to check the YAML format.
- The unused-code list comes from a name-based scan. Search for each name, including in notebooks, before deleting it.

## Acceptance Criteria

1. Each duplicate listed above has one definition.
2. No code listed for removal remains.
3. Reading an `asca_rules.yml` with a `schema_version` other than 4 raises an error that names the supported version.
4. Reading an inventory CSV with an unknown `ok` or `whole_ok` value raises an error that names the value.
5. The six ledger entries are in 0076, and the ledger file is deleted.
6. `uv run create_index` leaves `data/diachronica/index_diachronica.yml` and `diagnostics/parse/` unchanged.
7. `uv run compile_rules --compiler-config config/compile/asca/compiler_config.yml` leaves `diagnostics/compile/asca_rules.yml` unchanged.
8. `uv run validate_rules` leaves the success, error, and skipped CSVs in `diagnostics/inventory/` unchanged.
9. `uv run check` passes.

## Out of scope

- Moving or renaming code ([0080](0080-task-package-layout-and-names.md)).
- Documentation, except text that names removed code or formats ([0081](0081-task-docs-and-adr-cleanup.md) covers the rest).
- Reordering or restructuring the ASCA compile passes.
- The duplicate mappings in `config/pipeline/`, which are deliberate ([0053](0053-decision-compile-sample-mode-and-yaml-fields.md)).
- Renaming or removing the string renderer ([0078](0078-task-native-structured-compile.md)).

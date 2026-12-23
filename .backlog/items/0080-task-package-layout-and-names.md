Type: task
Status: ready
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Lay packages out as parse, compile, and validate, and drop "structured" from names, without changing output.
Blocked by: 0079

## Problem Statement

The pipeline is parse → compile → validate, but the packages do not match it. The parser is in `conlanger.structured`, a name that only separated it from the deleted legacy parser. Validation is in `conlanger.tools`, mixed with compile code. A reader cannot find a stage by its name.

## Description

### Package layout

| Package | Contents after this ticket |
| --- | --- |
| `conlanger.parse` | Everything in `structured`. The modules in `structured/parse/` move to the top of the package. `models/`, `config/`, `render/`, `io.py`, and `legacy_document.py` keep their names. |
| `conlanger.compile` | Current contents, plus `compiled_rules_yaml`, `compiled_rule_shape`, and `inventory_targets` from `tools`, and the compile functions from `index_inventory` (`CompiledIndexRule`, `compile_index_rule`, `iter_compiled_index_rules`). |
| `conlanger.validate` | `index_inventory` and `inventory_error_clusters` from `tools`. |
| `conlanger.utils` | Only modules that more than one package uses. |
| `conlanger.appliers`, `conlanger.scripts`, `conlanger.lexicon`, `conlanger.ml` | No change of contents. |

- Remove `conlanger.structured` and `conlanger.tools`. Do not leave aliases for the old paths.
- Move `prose_env`, `file_io`, and `input_stage_matrix` from `utils` to `parse`.
- Move `index_models` from `utils` to `compile`.
- `parse/models/` holds the rule models, so `structured/parse/models.py` needs a new module name.
- Arrange `tests/conlanger/` to match the packages.

### Names

| Now | New |
| --- | --- |
| `StructuredRule`, `StructuredSection`, `StructuredIndex` | `IndexRule`, `IndexSection`, `RuleIndex` |
| `load_structured_index`, `dump_structured_index` | `load_rule_index`, `dump_rule_index` |
| `load_structured_rule`, `dump_structured_rule` | `load_index_rule`, `dump_index_rule` |
| `docs/system/structured-rules-schema.md` | `docs/system/rule-index-schema.md` |

Remove "structured" from any other name where it only means "not legacy". Examples are `StructuredManualMappingHit`, `write_structured_parse_diagnostics`, and the test and fixture file names.

### Import rules

Enforce these with import-linter:

1. `parse` and `compile` do not import each other.
2. `parse` and `compile` do not import `validate` or `scripts`.
3. `utils` does not import any other `conlanger` package.

## Notes

- The string renderer keeps its `legacy` and `Tier1` names, including `structured_index_to_legacy_document`. The renderer may be deleted, so [0078](0078-task-native-structured-compile.md) decides what happens to them.
- `utils/series.py` stays in `utils`, because parse and compile both use it after 0079.

## Acceptance Criteria

1. The packages match the layout table, and `conlanger.structured` and `conlanger.tools` do not exist.
2. The names in the names table are replaced throughout `src`, `tests`, and `notebooks`.
3. "Structured" remains in a name in `src` or `tests` only in the renderer names listed in Notes, or where it does not mean "not legacy".
4. `uv run lint-imports` enforces the three import rules.
5. Module paths, names, and links in `docs/`, `GLOSSARY.md`, `CONTEXT.md`, `AGENTS.md`, and notebooks match the new layout. Links in `.backlog/` to the renamed schema page work.
6. The import cells in notebooks 05_01 and 06_01 run.
7. `uv run create_index` leaves `data/diachronica/index_diachronica.yml` and `diagnostics/parse/` unchanged.
8. `uv run compile_rules --compiler-config config/compile/asca/compiler_config.yml` leaves `diagnostics/compile/asca_rules.yml` unchanged.
9. `uv run validate_rules` leaves the success, error, and skipped CSVs in `diagnostics/inventory/` unchanged.
10. `uv run check` passes.

## Out of scope

- Splitting the rest of `index_inventory.py` into smaller modules.
- Rewriting documentation beyond paths, names, and links ([0081](0081-task-docs-and-adr-cleanup.md)).
- Command names, YAML keys, and output paths.

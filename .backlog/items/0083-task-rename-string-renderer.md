Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Rename the string renderer's `legacy` names and delete `load_legacy_document`.

## Problem Statement

The string renderer is on the main compile path, but its names call it `legacy`. Readers can think it is dead code left from the old parser.

## Description

### Delete `load_legacy_document`

Delete `parse/legacy_document.py`. Its callers are `compile_rules` and `notebooks/05_01_apply_sound_changes.ipynb`. Each caller does the same work itself:

1. Read the index with `load_rule_index`.
2. Render it with `render_rule_index` (the new name below), passing `feature_mappings=load_parser_config().feature_mappings`.

The feature mappings are required. Without them, the rendered feature names change.

Delete `test_legacy_document.py`. If it covers behaviour that no other test covers, move that coverage to the renderer tests.

### Rename

| Current | New |
| --- | --- |
| `parse/render/legacy_strings.py` | `parse/render/strings.py` |
| `structured_index_to_legacy_document` | `render_rule_index` |
| `render_legacy_index_rule` | `render_index_rule` |
| `render_legacy_rule_fields` | `render_rule_fields` |
| `Tier1RenderError` | `UnsupportedSegmentError` |
| `test_legacy_strings.py`, `test_legacy_strings_golden.py` | `test_strings.py`, `test_strings_golden.py` |
| `render_golden_slice_legacy.yml` | `render_golden_slice_strings.yml` |

Rename test functions, fixtures, constants, and variables that use `legacy` to match. Update the docs, docstrings, and notebook text that use the old names.

## Acceptance Criteria

1. `load_legacy_document` and `parse/legacy_document.py` no longer exist.
2. The names in the table are changed.
3. A case-insensitive search for `legacy` and `Tier1RenderError` in `src`, `tests`, `config`, `docs`, `notebooks`, `GLOSSARY.md`, `CONTEXT.md`, `AGENTS.md`, `README.md`, and `pyproject.toml` finds nothing related to the string renderer.
4. `uv run create_index` and `uv run compile_rules --compiler-config config/compile/asca/compiler_config.yml` leave their committed outputs unchanged.
5. The notebook cells that load the index run without errors.
6. `uv run check` passes.

## Out of scope

- Changing what the renderer produces.
- Native structured compile ([0078](0078-task-native-structured-compile.md)).
- Resolved backlog items.

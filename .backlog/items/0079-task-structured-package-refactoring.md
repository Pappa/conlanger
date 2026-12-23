Type: task
Status: needs-detail
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Refactor the structured rules implementation after cutover, without changing its output.

## Problem Statement

The structured parser was built beside the legacy parser, then became the only parser in [0074](0074-task-structured-sot-cutover-and-delete-legacy-parse.md). It still has duplicate code, unused code, and names from that period. These make it harder to read and change.

## Description

Refactor `src/conlanger/structured/` and the shared code it duplicates. Behaviour and output stay the same.

The 0074 review found these candidates:

- **Duplicate code**
  - `FeatureMapping` is defined in `utils/mappings.py` and `structured/config/models.py`.
  - `section_index_prefixes` is defined in `utils/series.py` and `structured/parse/overlays.py`.
  - `scripts/config_loaders.py` and `structured/config/loaders.py` each define `_load_yaml_dict`, `_load_feature_mappings`, `_load_group_mappings`, and `_load_compiler_series`.
- **Code with no callers in `src`**
  - `CompilerConfigStub` and `load_compiler_config_stub`
  - the public `load_manual_mappings`
  - `is_surface_parseable`
  - the token checks in `utils/series.py`, such as `is_correspondence_series_token`
- **Misleading names**
  - `load_legacy_document` and `render/legacy_strings.py` now mean "rendered to strings for compile", not a legacy format.

## Details needed

- Which candidates are in scope, and are there others?
- What should replace the "legacy" names?
- Should this be one ticket or several?
- Should the string renderer wait for the decision on [0078](0078-task-native-structured-compile.md), which would delete it?

## Acceptance Criteria

Provisional, until the details above are settled:

1. Each candidate agreed as in scope is fixed, or has a recorded reason for leaving it.
2. `create_index` and `compile_rules` (validate profile) produce files byte-identical to the committed `index_diachronica.yml` and `asca_rules.yml`.
3. Docs that name moved or renamed code are updated.
4. `uv run check` passes.

## Out of scope

- Changes to parse behaviour, the YAML schema, or compiled output.
- Native structured compile ([0078](0078-task-native-structured-compile.md)).

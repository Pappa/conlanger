Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Structured loaders for shared `config/` files and neutral corrections read in `validate_rules`.
Blocked by: 0063

## Problem Statement

Structured parse must read the same YAML config as legacy without importing `ingest` models; structured validate runs must not call `load_parser_config()` only to load corrections ([0058](../spikes/0058-structured-rules-migration.md) Q4–Q5).

## Description

Implement `structured/config/loaders.py` (and small config models) for paths in 0058 Q4 table: `parser_config.yml`, `manual_mappings.yml`, `ipa_mappings.yml`, parser `feature_mappings.yml` (parse-time Index normalization only), `index_corrections.yml`, and compile-time configs consumed later by scripts (`compiler_config`, `group_mappings` loaders may stub read until **0067**). Refactor `validate_rules` to load correction rule ids via a neutral helper in `utils` or `structured` that does not import `ingest`.

## Acceptance Criteria

1. Golden tests: loader output matches committed YAML fixtures for at least `parser_config`, `manual_mappings`, and `index_corrections`.
2. `uv run validate_rules` (legacy defaults) still passes; corrections summary unchanged.
3. Structured loader module has no `conlanger.ingest` / `conlanger.compile` imports.
4. `uv run check` passes.

## Notes

- Compile feature mappings are read at compile seam, not applied inside structured models ([0060](0060-task-split-feature-mappings-parse-compile.md)).
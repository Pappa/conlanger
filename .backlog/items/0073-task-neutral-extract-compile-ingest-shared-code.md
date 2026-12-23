Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Move shared code out of `ingest` so `compile` does not import `ingest` before parser deletion.

## Problem Statement

`compile` imports `ingest` at three sites today; deleting `ingest` without extraction breaks compile ([0058](../spikes/0058-structured-rules-migration.md) Q7 step 12, open question 8).

## Description

Relocate or duplicate neutral helpers: `IndexContext`-like projection types, `section_index_prefixes`, `flatten_nested_sets`, mapping models used by `utils/file_io` and `config_loaders`, per spike inventory. Update `coding-standards.md` / `sound-change-applier.md` to match `uv run lint-imports`. Remove ignored import exceptions that hide violations.

## Acceptance Criteria

1. `uv run lint-imports` passes with **no** `compile` → `ingest` imports (and structured contract still holds).
2. Legacy parse → compile → validate path unchanged in behavior (existing tests green).
3. `uv run check` passes.

## Notes

- May land partially before **0074** but must complete before legacy `ingest` deletion.
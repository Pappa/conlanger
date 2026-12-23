Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Scaffold `conlanger.structured` with ADR-0019 models, import-linter contract, and doc skeletons.
Blocked by:

## Problem Statement

There is no isolated package boundary for the greenfield structured parser ([0057](0057-decision-structured-rules-side-by-side.md)); without models and lint contracts, later tasks cannot land safely.

## Description

Add `src/conlanger/structured/` per [0058](../spikes/0058-structured-rules-migration.md) Q3: `models/` (`segments`, `contexts`, `rule`, `document`), stub `io.py`, and package `__init__`. Implement Pydantic models matching [ADR 0019](../../docs/adr/0019-structured-rules-typed-stages.md) (`extra="forbid"`). Add import-linter contract: `structured` must not import `ingest` or `compile` (and reverse). Create doc skeletons `docs/system/structured-rules-overview.md`, `structured-rules-schema.md`, `structured-rules-parse.md`, `structured-rules-compile.md` (labeled side-by-side / in development). Add one link row each in `docs/SYSTEM.md` and `CONTEXT.md`.

## Acceptance Criteria

1. `uv run lint-imports` passes with the new `structured` contract documented in `pyproject.toml`.
2. Unit tests round-trip representative `StructuredRule` / compact YAML examples from ADR-0019 through load/dump helpers in `structured.io`.
3. `uv run check` passes.
4. **`Status: resolved`**; plan **Tasks** table updated.

## Notes

- Field names: `value`, `modifiers`, `features` on atoms (not spike sketch `text` / `suffixes` / `matrix`).
- Decision rationale: [0062](0062-decision-structured-rules-implementation-breakdown.md).
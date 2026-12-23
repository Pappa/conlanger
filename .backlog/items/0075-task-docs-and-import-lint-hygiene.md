Type: task
Status: ready
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Fix documented compile↔ingest drift and broken parser doc paths from spike 0058.
Blocked by: 0063

## Problem Statement

Agent docs claim `compile` must not import `ingest`, but code and lint config contradict; parser doc references a missing path — misleading during structured cutover ([0058](../spikes/0058-structured-rules-migration.md) open question 8).

## Description

Align `docs/agents/coding-standards.md`, `docs/system/sound-change-applier.md`, and `docs/system/index-diachronica-parser.md` with actual imports and file layout. Either fix `index-diachronica-parser.md` path references or note supersession by `structured-rules-parse.md`. Document current lint-import ignore until **0073** lands.

## Acceptance Criteria

1. No doc states a rule that `lint-imports` falsifies without an explicit “until task 0073” note.
2. Parser doc paths exist or redirect to structured docs.
3. `uv run check` passes.

## Notes

- Independent of tier work; safe to pick up after **0063**.
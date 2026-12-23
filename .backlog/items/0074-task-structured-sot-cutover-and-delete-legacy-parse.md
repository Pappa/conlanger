Type: task
Status: ready
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Promote structured YAML to SoT and remove the legacy `conlanger.ingest` parser stack.
Blocked by: 0072, 0073, 0076

## Problem Statement

0057 requires deleting the string-based parser after parity; until cutover, two SoTs drift ([0057](0057-decision-structured-rules-side-by-side.md)).

## Description

After **0071** gates (or ledger): rename `index_diachronica_structured.yml` → `index_diachronica.yml` (and structured diagnostics paths to primary `diagnostics/` per owner-approved migration plan). Remove legacy parser code under `src/conlanger/ingest/` (parse passes, `IndexRule` string model), related tests, and `create_index` entrypoint if superseded. Update `pipeline_defaults.py`, ADR-0011 / glossary **Stages** for typed SoT, fold structured docs labels to primary. Keep Option A compile until a future Option C decision.

## Acceptance Criteria

1. Single committed SoT YAML with typed rules only; `uv run check` passes.
2. Parity gates re-run post-rename; inventory baselines updated only with documented owner approval.
3. `create_structured_index` (or renamed canonical command) is the documented ingest path in `docs/SYSTEM.md`.
4. Plan **0003** **Tasks** / **Not yet specified** updated; epic completion reviewed with owner.

## Out of Scope

- Deleting `conlanger.compile` or implementing Option C native compile.
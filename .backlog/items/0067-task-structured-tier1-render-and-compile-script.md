Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Tier-1 legacy-string renderer, `compile_structured_rules`, and first structured validate smoke path.
Blocked by: 0066

## Problem Statement

Phase 1 compile is **Option A** ([0059](0059-decision-structured-rules-phase1-gates.md)): structured rules must render to legacy-shaped strings and reuse `compile_rules` ([0058](../spikes/0058-structured-rules-migration.md) Q5).

## Description

Implement `structured/render/legacy_strings.py` for Tier-1 segment kinds. Add `compile_structured_rules` script: load structured YAML → render → existing compile pipeline → `diagnostics/structured/compile/asca_rules.yml` (v4 schema). Document defaults for `diagnostics/structured/inventory/`. Run `validate_rules` with `--compiled-in` and `--inventory-dir` pointed at structured outputs (validate profile: seed 0, no sampling).

## Acceptance Criteria

1. Golden tests: rendered string `stages`/`env`/`exception` for Tier-1 goldens match legacy parse output for the same `rule_id`s (field-level equality).
2. E2E smoke: `create_structured_index` (Tier-1 corpus) → `compile_structured_rules` → `validate_rules` exits 0 without writing to `diagnostics/inventory/`.
3. `compare_structured_parity` extended to emit first inventory diff summary (may be below gates).
4. `uv run check` passes.

## Out of Scope

- Tier 2+ renderer kinds (**0068** / **0069**).
# Structured rules compile (phase 1)

**Replacement implementation (in development).** Phase 1 uses **Option A** only ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)): **`structured.render.legacy_strings`** produces legacy-shaped `stages` / `env` / `exception`, then existing `compile_rules` logic runs unchanged.

## Planned script

`uv run compile_structured_rules` — structured YAML → render → `diagnostics/structured/compile/asca_rules.yml` (same v4 schema as [asca-rules-yaml-schema.md](./asca-rules-yaml-schema.md)).

## Validation

`uv run validate_rules` with `--compiled-in` and `--inventory-dir` pointed at `diagnostics/structured/` (task 0067).

## Import seam

Scripts may import both `conlanger.structured` and `conlanger.compile`; packages stay isolated via import-linter ([pyproject.toml](../../pyproject.toml)).
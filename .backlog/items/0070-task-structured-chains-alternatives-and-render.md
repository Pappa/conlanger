Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Multi-stage chains, optional outputs, parallel nulls, and compile fan-out render fidelity.

## Problem Statement

Inventory rows join on `(rule_id, step_idx, alt_idx)`; chains, alternatives, and parallel slots change compiled fan-out ([0058](../spikes/0058-structured-rules-migration.md) Q5, step 9).

## Description

Ensure structured `stages` model supports chains (length ≥3), parallel slots with unequal counts handling per legacy policy, optional outputs and nested sets at render time, and alignment with `expand_chained_index_rule` inputs. Extend renderer so `compile_structured_rules` produces v4 entries (`steps`, `alternatives`) matching legacy shape for goldens. Validate-profile compile for multi-stage rules.

## Acceptance Criteria

1. Goldens include chain (`Proto-Omotic-dʒ`), parallel (`Proto-Omotic-dz-ʃ-tʃ`), and at least one `alternatives`/`steps` inventory bundle from committed `asca_rules.yml`.
2. Inventory row counts for golden `rule_id`s match legacy validate run (same step/alt indices).
3. `uv run check` passes.

## Comments

`compile_structured_rules` with no `--compiler-config` loads `config/compile/asca/compiler_config.yml` (validate profile: `seed: 0`, `sample_*: false`, series mappings). Goldens compare that compile to committed `diagnostics/compile/asca_rules.yml`, and `(step_idx, alt_idx)` pairs to the legacy validate inventory:

- chain `Proto-Omotic-dʒ` (`steps`)
- aligned parallel `Proto-Omotic-dz-ʃ-tʃ` (`ʒ F F`)
- mixed parallel null `Bench-x2-s3`
- unequal slots `Shark-Bay-ɣ-s-d` (`ɣ s d > j dr / _#`)
- nested set `Egyptian-Arabic-s,zˤ,ʒʃ`
- optional output `Dizin-ʒ` (`alternatives`)
- composed chain `Balinese-r` (six `alternatives`/`steps` rows)

`uv run check`: 2079 passed, coverage 95.27%.

Checked-in `diagnostics/structured/compile/asca_rules.yml` and `diagnostics/structured/inventory/` are still the previous sample-profile snapshot. The next `compile_structured_rules` and `validate_rules` run replaces them.
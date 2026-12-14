Type: task
Status: ready
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Multi-stage chains, optional outputs, parallel nulls, and compile fan-out render fidelity.
Blocked by: 0069

## Problem Statement

Inventory rows join on `(rule_id, step_idx, alt_idx)`; chains, alternatives, and parallel slots change compiled fan-out ([0058](../spikes/0058-structured-rules-migration.md) Q5, step 9).

## Description

Ensure structured `stages` model supports chains (length ≥3), parallel slots with unequal counts handling per legacy policy, optional outputs and nested sets at render time, and alignment with `expand_chained_index_rule` inputs. Extend renderer so `compile_structured_rules` produces v4 entries (`steps`, `alternatives`) matching legacy shape for goldens. Validate-profile compile for multi-stage rules.

## Acceptance Criteria

1. Goldens include chain (`Proto-Omotic-dʒ`), parallel (`Proto-Omotic-dz-ʃ-tʃ`), and at least one `alternatives`/`steps` inventory bundle from committed `asca_rules.yml`.
2. Inventory row counts for golden `rule_id`s match legacy validate run (same step/alt indices).
3. `uv run check` passes.
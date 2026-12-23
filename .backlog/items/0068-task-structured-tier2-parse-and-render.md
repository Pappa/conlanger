Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Tier-2 matrices, subscripts, stress, variation, gaps, nested sets, and identity bindings (parse + render).
Blocked by: 0067

## Problem Statement

~14% of rules add matrices, subscripts, stress, `~`, `…`, `*`, and `! host =` shapes ([0058](../spikes/0058-structured-rules-migration.md)); without Tier 2, parity cannot approach 0059 gates.

## Description

Extend lexer/grammar and `legacy_strings` for: feature matrices on hosts, bare matrices, subscript kinds (series/slot/identity/collective/nth), stress mark, `variation`, `gap`, nested `set`, `Context.bindings`. Store Index feature names in structured YAML. Extend golden fixtures and `create_structured_index` coverage to Tier-1+2 heuristic band.

## Acceptance Criteria

1. Golden tests for Tier-2 examples from 0058 Q1 (e.g. `Proto-Omotic-VNC`, `Proto-Omotic-dz-ʃ-tʃ`, identity exception sample).
2. Rendered strings match legacy parse for Tier-2 goldens; Tier-1 goldens unchanged (regression).
3. `compare_structured_parity` inventory ok-rate report shows measurable improvement vs **0067** baseline (exact % recorded in ticket **Comments** on resolve).
4. `uv run check` passes.

## Notes

- Reconstruction `*` / `&` / `<…>`: explicit flags where feasible; else comment fallback per ADR-0019 / 0059 row 7.

## Comments

`compare_structured_parity --gate inventory` against `diagnostics/inventory`. Ticket 0067 did not record a rate. The baseline is the structured YAML at `11f5f948` (the 0067 corpus) compiled and validated with the same profile:

| split | 0067 baseline | after 0068 |
| --- | --- | --- |
| `rule-inventory-success.csv` | 62.24% (5926/union, structured rows 6212) | 70.31% (6743/union, structured rows 7099) |
| `rule-inventory-error.csv` | 7.04% | 11.00% |
| `rule-inventory-skipped.csv` | 100.00% | 100.00% |

Surface-unparsed rows fell from 2067 to 855. Typed stages: 8284. `uv run check` passed (2030 tests, coverage 95.41%).

Reconstruction `*`, `&`, and `<…>` stay in the literal spelling. `*` is infix in `t*ʰ`, so a separate flag would not round-trip; render concatenation matches the legacy string. A lone `*` immediately before `”` (`*”V`) is dropped on the typed stage, matching legacy stress normalization.
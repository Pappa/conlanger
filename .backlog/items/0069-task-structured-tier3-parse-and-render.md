Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Tier-3 prose, position, dialect, else, sporadic, and gloss handling (parse + render).

## Problem Statement

~16% of rules carry prose-derived `position`, `dialect`, `comment`, `sporadic`, and conditional language ([0058](../spikes/0058-structured-rules-migration.md)); these drive most parity risk if dropped into comments silently.

## Description

Add `structured/parse/prose.py` and extend `Context` population: `position` relations (`medial`, `in`, `near`, `adjacent_to`, `penult`), `dialect`, catch-all `/ else` → complementary exception (legacy F1 parity), gloss/uncertainty strip, `sporadic` flag. Render to legacy string or mapping shapes expected by `materialize_index_rule_env_exception`. Log any fallback that clears `env` to `comment` in parse diagnostics (counts against quality, not silent pass).

## Acceptance Criteria

1. Goldens for prose-heavy samples cited in 0058 (e.g. `Blin-t`, `Egyptian-Arabic-V` env, `else` rules).
2. No regression on Tier-1/2 goldens; full corpus `create_structured_index` completes with diagnostics file listing unparsed or fallback rules.
3. `compare_structured_parity` documents Tier-3 inventory delta vs legacy.
4. `uv run check` passes.

## Comments

`compare_structured_parity --gate inventory` against `diagnostics/inventory`, after `create_structured_index`, `compile_structured_rules`, and `validate_rules` on the structured compile.

| split | 0068 baseline | after 0069 |
| --- | --- | --- |
| `rule-inventory-success.csv` | 70.31% (6743/union, structured rows 7099) | 77.55% (7483/union, structured rows 7897) |
| `rule-inventory-error.csv` | 11.00% | 21.13% |
| `rule-inventory-skipped.csv` | 100.00% | 100.00% |

Surface-unparsed rows fell from 855 to 21 (18 `env_fallback`, 2 `unbalanced_braces`, 1 `parse_error`). Typed stages: 9136. `uv run check` passed (2065 tests, coverage 95.27%).

A grammar failure on the leftover string clears that string into `comment` and records `env_fallback`. Position and dialect already extracted from the same field stay on `Context`. `//` splits the environment so a `penult` tail can become a position, which is the relation the description names. Grammar-parseable leftovers such as `if _#` stay strings, matching the legacy field.
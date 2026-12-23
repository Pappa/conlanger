Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Tier-1 structured parse (lexer/grammar) and `create_structured_index` for ~70% construct band.
Blocked by: 0065

## Problem Statement

~70% of corpus rules use only literals, sets, optionals, class letters, boundaries, and focus ([0058](../spikes/0058-structured-rules-migration.md) tiers); they need typed `stages` without legacy string passes.

## Description

Implement `structured/parse/lexer.py`, `grammar.py`, `build.py` for Tier-1 constructs: arrow spine, env/exception split, literals (incl. digraph/trigraph as single `literal.value`), `{sets}`, `(optional)`, class letters, `#`/`$`/`%`, `_`, `∅`, compact YAML per ADR-0019. Wire `create_structured_index` script → `data/diachronica/index_diachronica_structured.yml`. IPA normalization from `ipa_mappings.yml` at parse. Emit parse diagnostics for rules not yet in tier coverage.

## Acceptance Criteria

1. Golden tests cover ≥10 representative Tier-1 `rule_id`s from 0058 Q1 table (incl. `Proto-Omotic-t`, set/env example `Proto-Omotic-a`).
2. Full index run produces structured YAML with **no string `stages`** on parsed rules; skipped rules match legacy `status`.
3. Identity gate from **0065** still 100% on metadata fields.
4. `uv run check` passes.

## Notes

- Naive `raw` split is insufficient for ~31% of rules; document unparsed rules in diagnostics until later tiers.
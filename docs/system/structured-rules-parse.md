# Structured rules parse

**Replacement implementation (in development).** HTML → `index_diachronica_structured.yml` via `create_structured_index`; Tier-1 typed `stages` (task **0066**); later tiers extend the same lexer.

## Package layout

`src/conlanger/structured/parse/` — `html_source.py`, `overlays.py`, `section_policy.py` (0065), `lexer.py`, `grammar.py`, `build.py` (Tier-1), plus prose handling in later tasks.

## Config inputs (read-only, shared paths)

Same YAML as legacy parse (`config/parser/*`); structured loaders live under `structured/config/` (task 0064). Feature name mappings apply at **compile**, not parse ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)).

## Diagnostics

Parse outputs under `diagnostics/structured/parse/` (not merged with legacy parse diagnostics).
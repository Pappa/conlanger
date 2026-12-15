# Structured rules parse

**Replacement implementation (in development).** Planned HTML → `index_diachronica_structured.yml` pipeline; package layout per spike [0058](../../.backlog/spikes/0058-structured-rules-migration.md) Q3.

## Planned location

`src/conlanger/structured/parse/` — lexer, grammar, prose handling, section policy, and `create_structured_index` orchestration (tasks 0065+).

## Config inputs (read-only, shared paths)

Same YAML as legacy parse (`config/parser/*`); structured loaders live under `structured/config/` (task 0064). Feature name mappings apply at **compile**, not parse ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)).

## Diagnostics

Parse outputs under `diagnostics/structured/parse/` (not merged with legacy parse diagnostics).
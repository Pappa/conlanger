# Structured rules schema

Shape of `data/diachronica/index_diachronica.yml`, written by [`create_index`](./index-diachronica-parser.md). Canonical policy: [ADR-0019](../adr/0019-structured-rules-typed-stages.md). Type definitions live under `src/conlanger/structured/models/`.

## Document

- **`StructuredIndex`**: `name`, `sections[]` (no top-level `rules` key).
- **`StructuredSection`**: `section`, `index`, optional `citation`, `comments`, `rules`, `status`.

## Rule

- **`StructuredRule`**: `rule_id`, `source`, `raw`, typed **`stages`**, optional `env` / `exception` as **`Context`**, plus optional `comment`, `sporadic`, `status`.

## Segments

Discriminated union on **`kind`**: `literal`, `class`, `matrix`, `null`, `boundary`, `syllable`, `focus`, `set`, `optional`, `gap`, `variation`.

Atom fields (ADR-0019): **`value`**, **`modifiers`**, **`features`**, **`subscript`**, optional **`matrix_text`** (Index bracket interior, including spacing), **`stressed`**. Sets may carry **`modifiers`** such as `(ʷ)` on the whole set.

## Compact YAML

Serialization rules are implemented in `conlanger.structured.io` (plain literals and `null` as bare scalars; single-slot stages without a `slots` wrapper; env focus/boundary tokens `_`, `#`, `$`, `%` where applicable).
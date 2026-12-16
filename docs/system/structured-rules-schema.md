# Structured rules schema

**Replacement implementation (in development).** Canonical policy: [ADR-0019](../adr/0019-structured-rules-typed-stages.md). Type definitions live under `src/conlanger/structured/models/`.

## Document

- **`StructuredIndex`**: `name`, `sections[]` (same shell as legacy parse output; no top-level `rules` key).
- **`StructuredSection`**: `section`, `index`, optional `citation`, `comments`, `rules`, `status`.

## Rule

- **`StructuredRule`**: `rule_id`, `source`, `raw`, typed **`stages`**, optional `env` / `exception` as **`Context`**, plus `comment`, `sporadic`, `status` as on legacy rules.

## Segments

Discriminated union on **`kind`**: `literal`, `class`, `matrix`, `null`, `boundary`, `syllable`, `focus`, `set`, `optional`, `gap`, `variation`.

Atom fields (ADR-0019): **`value`**, **`modifiers`**, **`features`**, **`subscript`**, optional **`matrix_text`** (Index bracket interior, including spacing), **`stressed`**. Sets may carry **`modifiers`** such as `(ʷ)` on the whole set. Not legacy spike names `text` / `suffixes` / `matrix`.

## Compact YAML

Serialization rules are implemented in `conlanger.structured.io` (plain literals and `null` as bare scalars; single-slot stages without a `slots` wrapper; env focus/boundary tokens `_`, `#`, `$`, `%` where applicable).
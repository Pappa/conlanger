# Structured rules parse

**Replacement implementation (in development).** HTML → `index_diachronica_structured.yml` via `create_structured_index`; typed `stages` from surface-syntax parse (task **0066**). Tier 2 (task **0068**) adds feature matrices, subscripts, the stress mark `”`, free variation `~`, gaps `…` / `(…X)`, nested sets, and identity bindings `Host = …`. Index feature names stay in the structured document; legacy-string render applies `feature_mappings.yml` at the compile seam. Prefix `”`, infix `”` before another segment, and `”` before `_` or `(` render as `:[+stress]`. A colon matrix on a stressed literal merges (`”a:[+long]` → `a:[+stress,+long]`). A lone `*` immediately before `”` and a segment is the Index spelling `*”V` and is not stored on the typed stage. Reconstruction `*`, `&`, and `<…>` otherwise stay in the literal spelling (`t*ʰ` is infix), which round-trips the legacy string without a separate flag.

## Package layout

`src/conlanger/structured/parse/` — `html_source.py`, `overlays.py`, `section_policy.py` (0065), `lexer.py`, `grammar.py`, `build.py`, and `prose.py` (task **0069**). Tier 3 strips gloss and uncertainty (`sporadic`), records `position` (`medial`, `in`, `near`, `adjacent_to`, `penult`) and `dialect` on `Context`, and rewrites a bare `/ else` to the previous rule's environment as `exception`. Legacy-string render emits the string or `IndexContext` mapping shape `materialize_index_rule_env_exception` already accepts. An environment the grammar cannot parse is moved to `comment` and listed in `diagnostics/structured/parse/unparsed_rules.csv` with reason `env_fallback:…`.

## Config inputs (read-only, shared paths)

Same YAML as legacy parse (`config/parser/*`); structured loaders live under `structured/config/` (task 0064). Feature name mappings apply at **compile**, not parse ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)).

## Diagnostics

Parse outputs under `diagnostics/structured/parse/` (not merged with legacy parse diagnostics).
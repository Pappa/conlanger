# Index Diachronica parse

Stage 1 of the pipeline **parse → compile → validate** ([ADR-0013](../adr/0013-parse-compile-validate.md)). `uv run create_index` turns Index Diachronica HTML into the typed, **applier-neutral** rule index `data/diachronica/index_diachronica.yml`.

Each **corpus rule** is an **`IndexRule`**: typed **`stages`**, optional **`env`** / **`exception`** (**`Context`**), **`raw`**, **`rule_id`**, and **`source`** ([ADR-0019](../adr/0019-structured-rules-typed-stages.md); field reference in [rule-index-schema.md](./rule-index-schema.md)). The HTML line is preserved in **`raw`** for audit ([ADR-0006](../adr/0006-html-source-of-truth-yaml-successor.md), [ADR-0016](../adr/0016-parse-pipeline-order-and-raw-semantics.md)).

**Scope:** parse-time only. Index feature names, class letters, length marks, nested sets, and chains stay as written in the Index. Applier syntax is produced at [compile](./compile-rules.md).

**Related:** [ADR-0004](../adr/0004-series-indices-per-section-maps.md) (series indices), [GLOSSARY.md](../../GLOSSARY.md).

## Package imports

| Package | Role | May import |
| --- | --- | --- |
| [`conlanger.parse`](../../src/conlanger/parse/) | Parse, typed models, YAML I/O, rendering to strings | `utils` |
| [`conlanger.compile`](../../src/conlanger/compile/) | Applier compile | `utils` |
| [`conlanger.validate`](../../src/conlanger/validate/) | Rule inventory validation | `compile`, `appliers`, `utils` |
| [`conlanger.utils`](../../src/conlanger/utils/) | Shared string helpers | — |

`parse` and `compile` never import each other; `uv run lint-imports` enforces it ([coding-standards.md](../agents/coding-standards.md#imports-and-package-layers)). `validate` and scripts sit above them.

## Document-level steps

`parse_html_tree` in [`parse/html_source.py`](../../src/conlanger/parse/html_source.py):

1. Load the HTML with lxml and turn `<sub>` into Unicode subscripts (`load_html_document`, `normalize_sub_tags`).
2. Make one section per `//section[@id]` with an `<h2>`; split the heading into dotted `index` and title.
3. Take the first non-`schg` `<p>` as the section `citation`, and later ones as `comments`.
4. Parse each `<p class="schg">` as one rule.
5. Rewrite a bare `/ else` rule: the previous rule's `env` becomes this rule's `exception` ([`section_policy.py`](../../src/conlanger/parse/section_policy.py)).
6. Set `status: skipped` on sections listed in `skip_sections`.

## Per-rule steps

`raw` is stored first and never rewritten. The other steps act on a **working copy** of the line, in this order:

| Order | Step | Code |
| --- | --- | --- |
| 1 | Rule listed in `skip_rules` → `status: skipped`, no further parsing | `section_policy.py` |
| 2 | **Index Diachronica correction** by rule id (`index_corrections.yml`) | `html_source.py` |
| 3 | **Manual mappings**, in definition order (`manual_mappings.yml`) | [`overlays.py`](../../src/conlanger/parse/overlays.py) |
| 4 | Whole-line quoted prose → empty `stages` plus `comment` | `utils/gloss.py` |
| 5 | **Section mappings**, merged by section ancestry | `overlays.py` |
| 6 | Collective subscripts (`Xₓ`) fan out per `series_expansions` | `overlays.py` |
| 7 | Prose: first-`;` comment, `sporadic` glosses, editorial glosses, stress prose, `position`, `dialect`, `//` tails | [`prose.py`](../../src/conlanger/parse/prose.py) |
| 8 | Surface grammar → typed segments: matrices, subscripts, stress mark `”`, variation `~`, gaps `…`, nested sets, identity bindings | [`lexer.py`](../../src/conlanger/parse/lexer.py), [`grammar.py`](../../src/conlanger/parse/grammar.py) |
| 9 | IPA character mappings on typed segments (`ipa_mappings.yml`) | [`build.py`](../../src/conlanger/parse/build.py) |

Notation details:

- `position` keys are `medial`, `in`, `near`, `adjacent_to`, and `penult`.
- The stress mark `”` is stored as `stressed: true` on the segment.
- A lone `*` immediately before `”` and a segment is Index spelling and is not stored. Reconstruction `*`, `&`, and `<…>` otherwise stay in the literal's spelling.
- Correspondence-series indices (`h₁`, `s₁`) stay literal; compile maps them.

## Lines the grammar cannot parse

The rule is kept with its `raw` and empty `stages`, and is listed in `diagnostics/parse/unparsed_rules.csv`. This includes lines with no `→`. If only the environment fails, it moves to `comment` and the reason is `env_fallback:…`.

## Feature name mappings (render vs compile)

The YAML keeps **Index** feature names. Two tables apply later:

1. `config/parser/feature_mappings.yml` applies when typed rules are rendered to strings for compile: Index synonyms, polarity inverts, and tone rows.
2. `config/compile/asca/feature_mappings.yml` applies during ASCA compile: ASCA renames, feature **bundles**, and place geometry.

Nested sets are also flattened at render. See [compile-rules.md](./compile-rules.md#from-typed-rules-to-strings).

## Outputs

| Output | Path |
| --- | --- |
| Rule index | `data/diachronica/index_diachronica.yml` |
| Manual mapping hits | `diagnostics/parse/manual_mappings_matched_rules.csv` |
| Unparsed rules | `diagnostics/parse/unparsed_rules.csv` |

`create_index` also prints a warning for each manual mapping or correction that matched no line.

## `config/parser/parser_config.yml`


| Key                       | Purpose                                                                                                                                                                                                                                                     |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ipa_mappings_confidence` | Which `config/parser/ipa_mappings.yml` confidence levels apply at parse (empty = all rows)                                                                                                                                                                 |
| `series_expansions`       | Collective subscript fan-out (`Hₓ` → `h₁, h₂, h₃`, …)                                                                                                                                                                                                       |
| `section_mappings`        | Section-scoped token rewrites (`"10.1": {"*D": "D", …}`); applies to matching section and all descendants; child row overrides ancestor for the same `from` key (ticket 97) |
| `skip_sections`           | List of `{id, reason}` — `id` matches section `index`; `reason` is operator documentation only. Listed sections gain `status: skipped` in parsed YAML.                                                                                                      |
| `skip_rules`              | List of `{id, reason}` — `id` matches HTML **rule id**; `reason` becomes optional index `comment`. Listed rules gain `status: skipped`.                                                                                                                     |


---



## Planned / deferred parse-time work


| Step                                                              | Status                                | Order | Rationale                                                                                                                                                                                                  |
| ----------------------------------------------------------------- | ------------------------------------- | ----- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Positional slots (`C₁C₂ → C₂`)                                    | planned (compile-time)                | TBD   | ASCA reference syntax (`C=1`, bare `2`) is applier-specific; index stays Index-shaped. See [positional-slots research](../../.backlog/spikes/0033-positional-slots-and-identity-subscripts.md).       |
| Identity subscripts (`V₀V₀ → V₀`)                                 | planned (compile-time)                | TBD   | Same policy as positional slots.                                                                                                                                                                           |
| Class letter expansion (`S`, `A`, `R`, …)                         | implemented at **compile**, not parse | —     | Avoid baking ASCA syntax into applier-neutral YAML (pass 14).                                                                      |
| Feature matrix Phase 2+ (remaining place/manner, pitch accent, …) | planned                               | TBD   | Tone pass shipped (62); other deferred features stay inventory-driven.                                                                |
| Whitespace tokenisation inside brackets                           | deferred                              | TBD   | Most polarity-space cases handled by feature regex; multi-word tone names are CSV keys with spaces.                                                                                                        |
| Meta-notation (`X0`, `Xn`, retroflex marks, repetition groups)    | deferred (cluster-driven)             | TBD   | No evidence-based ASCA expansion without inventory clustering.                                                                                                                                             |
| Section-local abbreviations (`TŠ`, uppercase `S₁`)                | partial (cluster-driven)              | TBD   | Owner-curated `section_mappings` rows at parse (ticket 97); bulk authoring inventory-driven.                               |
| Global abbreviation table authorship                              | removed                               | —     | Document-level `abbreviations` key dropped from parse output; section mappings are config-driven, not stored tables.                                                                                       |
| Edge-split / parse-time auto-skip for unrepresentable lines       | removed                               | —     | `status: skipped` is config-only (ticket 89); gloss-only lines keep empty `stages`; lines the grammar rejects are listed in `unparsed_rules.csv`.                             |
| Prose-environment mapping (comment paragraphs → structured `env`) | planned (spike)                       | TBD   | `comment` field captures qualifiers; structured env from prose not specified.                                                                                                                              |
| Dedicated smart-quote normalizer                                  | partial                               | TBD   | Embedded/trailing `"`/`"` stripped as glosses at parse (pass 24); typographic apostrophe `'` → ejective at **compile**.                |
| Correspondence-series index mappings                              | compile-time                          | TBD   | Section-scoped rows authored in `config/compile/asca/compiler_config.yml` (ticket 75); PIE laryngeals seeded in `global`. |


---



## Pipeline placement


| Stage                                   | Doc                                                  |
| --------------------------------------- | ---------------------------------------------------- |
| **Index Diachronica parse** (this page) | `uv run create_index`                                |
| Applier compile                         | [compile-rules.md](./compile-rules.md) (`uv run compile_rules`) |
| Validate                                | [validate.md](./validate.md) (`uv run validate_rules`) |


See also [SYSTEM.md](../SYSTEM.md#pipeline-stages).
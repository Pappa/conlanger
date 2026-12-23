# Sound-change applier compile

Applier compile turns one **sound-change section** (index dict) into a concrete backend string. ASCA is the first backend; Brassica is deferred ([ADR-0001](../adr/0001-sound-change-applier-backends.md)).

Compile reads each **corpus rule**’s **`stages`** spine (adjacent-pair expansion for chains), materialised **`env`** / **`exception`**, then builds compile-time **`input`**, **`output`**, **`env`**, and **`exception`** on `SoundChangeRule` — those four names are **not** YAML keys on the index ([ADR-0011](../adr/0011-index-rule-stages.md)). Corpus YAML and **`raw`** are **never modified**; transforms apply only to emitted applier strings.

**Primary code:** [`compile/asca/pipeline.py`](../../src/conlanger/compile/tools/asca/pipeline.py) (`compile_asca_rule_fields`, `compile_asca_field_pre_subscript`, `compile_asca_field_post_subscript`), [`rules.py`](../../src/conlanger/compile/models/rules.py) (pydantic `DiachronicSeries`, `SoundChangeRule`), [`appliers/asca.py`](../../src/conlanger/appliers/asca.py) (`validate_asca`). **Field / set tokenization** uses [`bracket_scanner.py`](../../src/conlanger/utils/bracket_scanner.py) via [`structures.py`](../../src/conlanger/compile/tools/asca/structures.py) (`split_outside_groupers`) and [`sets.py`](../../src/conlanger/compile/tools/asca/sets.py) (`split_set_members`, `split_braced_set_members`). **Package imports:** `compile` may import `utils` only (not `ingest`). See [parse doc](./index-diachronica-parser.md). See [ADR-0014](../adr/0014-per-field-asca-compile.md).

**Related:** [ADR-0002](../adr/0002-applier-neutral-yaml-rule-index.md) (applier-neutral index), [ADR-0003](../adr/0003-validate-after-applier-compile.md) (validate after compile), [asca-rules-yaml-schema.md](./asca-rules-yaml-schema.md) (compiled `asca_rules.yml` v3).

---

## Overview

```text
index section dict
        │
        ▼  DiachronicSeries(section, format="asca")
        │     holds section; assembles ASCA .rsca parts
        ▼  str(DiachronicSeries)  →  temporary .rsca
        ▼  validate_asca(...)  →  asca validate -r … ; asca run <probe.wsca> --rules <file>
```

Requires **ASCA 0.10.3** from the private fork (`validate` + `run`). Install per [DEV.md](../DEV.md#asca-sound-change-rule-validation).

Parse-time transforms are documented in [index-diachronica-parser.md](./index-diachronica-parser.md). Operator compile output is [compile-rules.md](./compile-rules.md) (`uv run compile_rules`). Inventory and compile validation are in [validate.md](./validate.md).

---

## Section assembly

`DiachronicSeries` compiles one sound-change section to ASCA-ready `.rsca` text.

| Order | Part class | Condition | ASCA render prefix |
| ---: | --- | --- | --- |
| 1 | `RuleTitle` | always | `@ {index} - {section}` |
| 2 | `RuleCitation` | `section.get("citation")` | `# citation: …` |
| 3 | `RuleComment` | `section.get("comment")` | `\t# …` |
| 4+ | `SoundChangeRule` | each item in `section["rules"]` unless the **section** has `status: skipped` | `\t{compiled rule}` or `#\t{raw}` when the **rule** has `status: skipped` |

`str(DiachronicSeries)` joins parts with newlines → `.rsca` body shape.

`SoundChangeRule` requires compile fields `input` and `output` (derived from **stages**); optional `env`, `exception`. Corpus rules with `status: skipped` render as commented ASCA lines (`#\t` + `raw`); excluded from `_active_rule_changes`. Boolean `skip` / `skipped` are not compile flags. Compiled text is stored in `value` at construction via per-field compile ([ADR-0014](../adr/0014-per-field-asca-compile.md)).

---

## Structured `env` / `exception` (`IndexContext`)

Corpus rules may carry structured **`IndexContext`**-shaped mappings on `env` or `exception` in YAML ([ADR-0017](../adr/0017-structured-env-exception-indexcontext.md)) instead of a bare Index-shaped string. **`DiachronicSeries`** materializes those fields to compile strings via [`materialize_index_rule_env_exception`](../../src/conlanger/compile/resolve_index_rule.py) before constructing **`SoundChangeRule`** (compile-time model; it accepts string env/exception only).

**Syllable env focus:** When the condition is “segment anywhere in a syllable matching features,” compile emits **underline structures** `<(..)_(..)>:[±F…]` (or word-edge variants below). The `_` is **inside** the template, not a separate leading env underscore before a bare `%` or `$` host. Segment-adjacent env (`e:[+stress]_`, `C_CV`, prose tails) keeps ordinary `_` focus on segments; env sets join those with classified syllable scopes (`:{e:[+stress]_, <(..)_(..)>:[+lo]}:`). See [0039-index-syllable-position-u-hash](../../.backlog/spikes/0039-index-syllable-position-u-hash.md) and [asca-rule-validity](../../.backlog/spikes/0032-asca-rule-validity.md) (underline `_` placement).

| Input | Compile projection |
| --- | --- |
| Legacy scalar string | Passthrough unchanged |
| `position.adjacent_to` / `position.near` only | Relation-keyed template from [`config/compile/asca/compiler_config.yml`](../../config/compile/asca/compiler_config.yml) `position_templates` (`_,{v}` by default per relation; missing keys do not project) |
| `position.in` only | Classified targets map in [`position_in_projection.py`](../../src/conlanger/compile/position_in_projection.py) at materialize (`resolve_index_context_to_string`). Examples (see `tests/conlanger/compile/test_position_in_projection.py`): `#%` / `#U` → `#<(..)_(..)>`; `U#` / `%#` → `<(..)_(..)>#`; `U[-stress]` / `U[+hi]` / `U[+lo]` → `<(..)_(..)>:[±F]`; `#U:[+stress]` → `#<(..)_(..)>:[+stress]`; `U:[+stress][+lo]` → `<(..)_(..)>:[+stress][+lo]`; `#U[+stress]#` → `#<(..)_(..)>:[+stress]#`. Unclassified targets use `position_templates.in` (`in {v}`). With structural `context`, classified `in` joins as `context in <(..)_(..)>:…` via `materialize_position_in_asca` (not `context in $[±stress]`), except when `context` already carries segment `_` focus or is a syllable-boundary host (`%u`, `$…`) and `position.in` is a mechanical word-edge syllable marker — then materialize emits `:{context, #<(..)_(..)>}:` (or `<(..)_(..)>#` variant) instead of `context in …` (ticket 0051). Legacy **string** envs use the syllable-position pipeline for embedded `… in U…` / `O_ in #U` / env-set tails (tickets 98, 174, 0048, 0051). |
| `context` + neighbour / `in` `position` | Comma-joined: structural `context`, then projected relation template |
| `position.medial` on **env** | Env `_` when there is no structural `context` and no `exception` field; **exception** always gains medial boundary `#_, _#` (`MEDIAL_BOUNDARY_EXCEPTION`), merged with any existing exception string (comma-separated). Structural `context` on env is kept. |
| Index syllable-class env (string or post-mapping) | [`syllable_position.py`](../../src/conlanger/compile/tools/asca/syllable_position.py) after group mappings (`apply_syllable_position_compiled_overrides`; see `tests/conlanger/utils/test_syllable_position.py`): mechanical `#U` / `U#` → `#<(..)_(..)>`, `<(..)_(..)>#`, or paired env-set exceptions; whole-field `U[±F]` / `%[±F]` → `<(..)_(..)>:[±F]`; `context in U[±stress]` → `:{context, <(..)_(..)>:[±stress]}:` or `context in <(..)_(..)>:[±stress]`; `in U:[+stress]…` → `<(..)_(..)>:[+stress]…`; `seg_ in U[+lo]` → `:{seg_, <(..)_(..)>:[+lo]}:`; bare `%[±F]` inside an existing `:{…}:` set is rewritten to the underline scope. |
| `dialect` | Preserved in YAML only in v1 (no compile gating) |

Implementation: [`project_index_context.py`](../../src/conlanger/compile/project_index_context.py) (`resolve_index_context_to_string`, `resolve_rule_env_exception_for_compile`; rule-level medial pairing).

---

## Per-rule ASCA compile pipeline

Per-field transforms run on `input`, `output`, `env`, and `exception` separately at `SoundChangeRule` construction; cross-field subscript expansion shares a `declared` set (output last); fields join only when building `value` ([`compile_asca_rule_fields`](../../src/conlanger/compile/tools/asca/pipeline.py), [`SoundChangeRule`](../../src/conlanger/compile/models/rules.py)).

| Step | Status | Order | Rationale | What breaks if reordered |
| --- | --- | ---: | --- | --- |
| Compile feature matrix mappings | implemented | 1½ | `normalize_feature_matrices_in_field` with `config/compile/asca/feature_mappings.yml` (`CompilerConfig.feature_mappings`): bundles, ASCA target renames, polarity inverts not applied at parse. | **Before `%`/`$` symbol pass and group mappings** — bundles must expand inside `[...]` before class-letter expansion. |
| Index `%` / stem `$` → ASCA `$` | implemented | 1 | `normalize_symbols_for_asca` on each field before group mappings; stem `$` preserved; `%ː` held for length pass. | **Before pre-subscript group mappings** — U→`%` must see boundary `%` already projected to `$`. |
| Drop mixed parallel null columns | implemented | 0 | Index parallel-column `∅`/`*` beside other segments → omit null tokens before join (`c ɲ > ∅ n` → `c ɲ > n`). Pure `x > ∅` unchanged. | Must run on separate `input`/`output` fields **before** compile — ASCA deletion/insertion rules require bare null sides. |
| Expand parallel output null branches | implemented | 0b | `∅` inside output correspondence sets (`{r,h} > {∅,h}`, `{m,ɲ} n > {ɲ,∅} {ŋ,∅}`) → `SoundChangeRule.alternatives` with per-branch compiled rules; inventory `alt_idx`. Uneven multi-column branch counts out of scope. | Runs via `_build_parallel_null_set_alternatives` after optional-output detection (ticket 66). |
| Per-field pre-subscript transforms | implemented | 2–5 | Each field: ellipsis → series mappings → section-local abbreviations → superscript modifiers → group mappings. | Cross-field subscripts must see expanded class letters per field before shared `declared` binding. |
| Index identity exceptions (`! Host = seg`) | implemented | 7½ | `resolve_index_identity_exceptions`: Family A env-slot splice → `compiled_exception`; Family B input narrowing (`-seg`) with `compiled_exception = None`. Deferred Family B after host-bracket normalization when input uses Index bracket matrices (`V[-long]`). | **After group mappings, before subscripts** — RHS class letters must expand first; Family B bracket deferral runs again after `normalize_asca_host_bracket_matrices`. |
| Cross-field subscript expansion | implemented | 3 | `expand_subscript_references_across_fields`: input declares, env/exception next, output last. | **Before post-subscript length marks** — ref digits like `0ː` need length normalization after expansion. |
| Per-field post-subscript transforms | implemented | 6–10 | Each field: length → tone → apostrophe → ejective → breve → meta notation. | Length/tone/ejective order unchanged from spike 38. |
| Bare env/exception feature matrices | implemented | 7¾ | `resolve_bare_env_exception_feature_matrices`: bare `env: '[±F]'` → segment-at-focus matrix on **input**, `env = _`; bare `exception: '[±F]'` → inverse polarity on **input**, `compiled_exception = None`. | **After post-subscript on I/O, before I/O `normalize_asca_host_bracket_matrices`** — bracket merge on input, then colon normalization. |
| I/O host+bracket matrices → colon | implemented | 8 | `normalize_asca_host_bracket_matrices` on compiled input/output (ticket 121). | After bare env/exception cross-field step when input carries merged matrices. |
| Env/exception host+bracket matrices → colon | implemented | 10½ | `normalize_asca_host_bracket_matrices` on compiled env/exception after post-subscript (ticket 131 Family C). | **After env/exception post-subscript, before set wrapping** — neighbour-host postfix (`C[+voice]_` → `C:[+voice]_`); standalone neighbour templates (`_[+rtr], [+rtr]_`) pass through. |
| Env/exception merge adjacent / colon-chained matrices | implemented | 10¾ | `normalize_asca_adjacent_feature_matrices` on compiled env/exception after host-bracket colon pass (tickets 124, 133). | **After env/exception `normalize_asca_host_bracket_matrices`, before set wrapping** — merges `][` and `:[a]:[b]` on one host (e.g. class expansion + stress). |
| Join compiled fields | implemented | render | `input > output / env // exception` into `SoundChangeRule.value`. | Join is render-only; no join-then-rewrite pipeline. |

**Research:** [positional-slots-and-identity-subscripts.md](../../.backlog/spikes/0033-positional-slots-and-identity-subscripts.md), [subscript-notation-index-asca-brassica.md](../../.backlog/spikes/0034-subscript-notation-index-asca-brassica.md).

### Class-letter expansion boundaries

`apply_asca_group_mappings_to_string` ([`group_mappings.py`](../../src/conlanger/compile/tools/asca/group_mappings.py)) expands Index class letters only **outside** `[...]` feature matrices. A letter is recognised when both boundary checks pass:

| Boundary | Allows expansion when… | Examples |
| --- | --- | --- |
| **Before** | At field start, or immediately after delimiter / peer uppercase class / length mark `ː` / hyphen / digit / closing `)` or `]` / ellipsis `…` / `ʔ` / `ç` | `SR` → `P[+son,-syll]`; `VOR` → `VO[+son,-syll]`; `VːR` → `Vː[+son,-syll]`; `V3R` → `V3[+son,-syll]`; `(C,0)U` → `(C,0)%`; `ʔR` → `ʔ[+son,-syll]`; `çT` → `çP:[-voice]` |
| **After** | Next char is punctuation (incl. `(` and `…`), length mark `ː`, field end, glued uppercase class, IPA extension (`U+0250–U+02AF`), ASCII lowercase segment literal, or extra modifiers outside that block (`β`, `ʱ`, `ŋ`, `ç`) | `Tʃ` → `P:[-voice]ʃ`; `Kr` / `rK` → `C:[…]r` / `rC:[…]`; `_Ra` → `_[+son,-syll]a`; `_%U(` → `_%%(`; `Eβu` → `V:[+front]βu`; `Bʱ` → `V:[+back]ʱ`; `EːBː` → `V:[+front]ːV:[+back]ː`; `Kç` → `C:[…]ç` |

**Unglued pass:** after optional-labial / suffix-labial / bare expansion, any **remaining** mapped uppercase letter whose previous character is **not** a Before delimiter still expands when After succeeds. That covers lowercase IPA prefixes (`rK`, `sTP`, `nQ`, `hR`) without re-expanding mapping results (`S` → `P` stays `P`).

**Blocked (intentionally):** subscript digits (`C₁`, `S₁` unchanged). **Mapped uppercase class letters** in a rule segment expand even after a lowercase IPA prefix (`rK`, `sTP`, `nQ`) — the uppercase letter is always the class, not part of a literal digraph. Labialized forms (`Kʷ`, `K(ʷ)`) use separate passes before bare expansion.

Unmapped uppercase letters that pass both boundaries but are not in `CompilerConfig.group_mappings` and are not ASCA-native groupings (`C`, `O`, `S`, `P`, `F`, `L`, `N`, `G`, `V`) stay literal.

---

## Brassica

Future backend; compile transforms and validation will mirror the [ADR-0003](../adr/0003-validate-after-applier-compile.md) pattern.

---

## Compile validation

Compile validation is part of the **validate** stage ([validate.md — Compile validation](./validate.md#compile-validation)). It runs **after** applier compile, not at HTML→YAML ingest ([ADR-0003](../adr/0003-validate-after-applier-compile.md)).

Corpus `status: skipped` → `#\t{raw}` in ASCA output; `_active_rule_changes` excludes them from validation. See [validate.md](./validate.md) for `validate_asca` API, probe wordlists, validation tiers, and inventory integration.

---

## Pipeline placement

| Stage | Doc |
| --- | --- |
| Index Diachronica parse | [index-diachronica-parser.md](./index-diachronica-parser.md) |
| **Applier compile** (this page) | — |
| Validate | [validate.md](./validate.md) |

See also [SYSTEM.md](../SYSTEM.md#pipeline-stages).

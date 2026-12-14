# Structured rules migration spike

Spike for item [0058](../items/0058-spike-structured-rules-migration.md). Parent plan: [0003](../items/0003-plan-cleaned-rule-index.md). Decision being sized: [0057](../items/0057-decision-structured-rules-side-by-side.md).

## TLDR

**Verdict: go, with a staged plan.** A greenfield `StructuredRule` stack is feasible. The corpus is small and regular enough to model fully: 9,201 rule lines in 811 sections. About 70% of the non-skipped rules use only plain constructs (literals, sets, optional parts, class letters, boundaries). Another 14% add feature matrices, subscripts, stress marks or similar. The last 16% carry prose, comments, `sporadic` flags or structured `position`/`dialect` contexts. A `Segment` union of about 11 kinds covers every construct found, with no ASCA-specific fields. Nested sets, `(ː)` optional length and `a~b` variation all fit as first-class kinds.

**Size and risk.** Expect roughly 2,500–3,500 new lines for parse, plus about 300–500 for a **legacy-string renderer** (Option **A** in Q5; owner choice for the first side-by-side phase), plus equal test code. Legacy **compile**, **validate**, and inventory-from-disk stay on the existing path once rules are rendered back to string `stages` / `env` / `exception`. That defers a native structured compile (Option C, about 1,500–2,500 lines) until cutover or later. Parse is still about the size of the legacy parse stack (about 2,900 lines including shared helpers and loaders). The expensive part is the long tail of prose handling at parse, not re-implementing the 4,962-line compile package yet. A naive "split on `→`, `/`, `!`" reproduces the legacy `stages`/`env`/`exception` for only 69% of active rules, so the legacy passes matter for about 3 in 10 rules.

**Parity.** Reaching **≥ 95% validate `ok` alignment** is realistic once the plain and matrix tiers (about 84% of rules) work and most prose handling is in place. It is a weak gate on its own, because the legacy stack already passes 97.3% of rows and a rule that silently drops its environment still validates. **Byte-identical `asca_rules.yml` is high effort and low value.** It needs the same RNG draws, the same pass order and bug-for-bug string quirks. Treat it as a diff report with a deviation ledger, measured only in the validate profile (seed 0, no sampling). Two blockers need an owner call before the work starts: where the legacy `ingest` code that `compile` and `config_loaders` still import must go (see Q7), and the exact meaning of "parity A" (see Open questions).

## Method and limits

- **Primary sources:** repo source and config (cited by path), the committed legacy outputs `data/diachronica/index_diachronica.yml` and `diagnostics/compile/asca_rules.yml`, the committed inventory `diagnostics/inventory/rule-inventory-summary.md`, the HTML `data/diachronica/index_diachronica.html`, and the project ADRs and glossary.
- **No external spec was needed.** ASCA syntax rules are already settled in spikes [0032](./0032-asca-rule-validity.md) and [0043](./0043-field-isolation-compile-validation.md); this spike does not re-derive them.
- **How counts were made.** I ran read-only Python (via `uv run python`) over the legacy YAML (`raw` field and parsed `stages`/`env`/`exception`). Patterns are regex heuristics, not a grammar. `raw` is the HTML-faithful line ([ADR-0016](../../docs/adr/0016-parse-pipeline-order-and-raw-semantics.md)), so `raw` counts describe the source. Counts on parsed fields describe the legacy parser's output. Each table says which it uses. Counts can overlap and are best read as ±a few percent.
- **No production code was written.** Throwaway scripts lived outside the repo. Section "Q2" holds a schema sketch only.
- **Nothing was run that needs the ASCA binary.** Validate numbers are quoted from the committed summary, not re-measured.

---

## Q1. Construct inventory

### Corpus size (legacy parse of the HTML, file dated 2026-12-07)

| Fact | Value | Source |
| --- | --- | --- |
| Rule lines (`<p class="schg">`) in the HTML | 9,201 | `grep -o 'class="schg"' data/diachronica/index_diachronica.html` |
| Rules in legacy YAML, all with unique `rule_id` | 9,201 | `data/diachronica/index_diachronica.yml` |
| Sections / with rules / `status: skipped` | 811 / 714 / 58 | same file |
| Rules with `status: skipped` | 62 | same file |
| Rules per `stages` length: 0 / 2 / 3 / 4 / 5 | 62 / 8,931 / 188 / 17 / 3 | same file |
| Rule keys in use | `rule_id`, `source`, `raw`, `stages`, `env` (5,030), `comment` (1,366), `sporadic` (414), `exception` (358), `status` (62) | same file |
| `env` as plain string / structured mapping / absent | 4,905 / 125 / 4,171 | same file |
| `exception` as plain string / mapping / absent | 342 / 16 / 8,843 | same file |
| Mapping keys on `env`/`exception` | `position` 127, `dialect` 14, `context` 9 | same file |
| `position` relations | `medial` 54 (bool), `in` 37, `near` 19, `adjacent_to` 16, `penult` 1 | same file; [ADR-0017](../../docs/adr/0017-structured-env-exception-indexcontext.md) |

The shell in 0057 says "`name`, `sections`, `rules`". The real shell is `name` plus `sections[]`, and each section holds its own `rules[]` ([`index_models.py`](../../src/conlanger/ingest/models/index_models.py) `Index`, `IndexSection`). There is no top-level `rules` key. The structured document should keep the real shape.

### Constructs, with frequency and example

"Raw %" is the share of all 9,201 `raw` lines that contain the construct. An example `rule_id` is given for each. Counts marked "parsed" come from legacy `stages`/`env`/`exception` after parse.

| # | Construct | Raw lines (raw %) | Example (`rule_id` → `raw`) | In 0057 minimum list? |
| --- | --- | --- | --- | --- |
| 1 | Arrow spine, one step | 8,931 `stages` of length 2 (97%) | `Proto-Omotic-t` → `t → ∅ / _s#` | implied |
| 2 | Chain (≥ 3 stages) | 208 `stages` of length ≥ 3 | `Proto-Omotic-dʒ` → `dʒ → tʃ → ʃ` | implied |
| 3 | Parallel slots (`a b c → d e f`) | 2,511 (27%) with ≥ 2 slots in stage 1; 207 rules with unequal slot counts across stages (parsed) | `Proto-Omotic-dz-ʃ-tʃ` → `dz ʃ tʃ → ʒ s₁ s₂` | partly ("aligned slots") |
| 4 | Environment `/ …` | 5,431 (59%) | `Proto-Omotic-t` | yes |
| 5 | Exception `! …` | 294 (3.2%); 342 string + 16 mapping exceptions parsed | `Kafa-s` → `s → ʃ / !V_` | yes |
| 6 | Catch-all `/ else` | 107 | `Blin-ɢʷ` → `ɢ(ʷ) → x(ʷ) / else` | no |
| 7 | Literal IPA graphemes (incl. diacritics, superscripts) | 506 with combining marks (5.5%); 1,163 with `ʰ ʷ ʲ` (12.6%); 10 with tie bars | `Proto-Abazgi-zʷʲ-tsʷʲʼ-dzʷʲ` | yes |
| 8 | Length mark `ː` | 1,392 (15.1%) | `Proto-Omotic-aː` | partly |
| 9 | Optional length `a(ː)` | 245 (2.7%) | `Proto-Omotic-aː` → `a(ː) → e(ː) / _{ʕ,q}$` | yes (named) |
| 10 | Optional group `(X)`, any content | up to 741 lines contain `(…)` that is not `(ː)`; this includes prose in parentheses, so treat as an upper bound | `Proto-Omotic-a` → `a → o / #Cw_{(d)l,s₃}` | no |
| 11 | Set `{a,b}` | 2,493 (27.1%) | `Proto-Omotic-a` | yes |
| 12 | Nested set `{{…},…}` | 22 (0.2%) | `Egyptian-Arabic-s,zˤ,ʒʃ` → `{{s,z}(ˤ),ʒ}ʃ → ʃː` | no |
| 13 | Null `∅` / `Ø` | 1,686 (18.3%); 110 inside sets | `Proto-Omotic-t` | symbols |
| 14 | Word boundary `#` | 1,651 (17.9%) | `Proto-Omotic-t` | yes |
| 15 | Stem boundary `$` | 75 (0.8%) | `Proto-Omotic-aː` | yes |
| 16 | Syllable boundary `%` | 121 (1.3%) | `Cypriot-Arabic-w` → `w → v / _%` | yes |
| 17 | Syllable class `U` (mostly in env) | 158 (1.7%) | `Egyptian-Arabic-V` → `V → Vː / C_CV in U[-stress]` | no |
| 18 | Class letter, bare | 3,540 lines with any capital (38.5%). Parsed counts, all fields: `V` 2,156; `C` 1,417; `N` 291; `T` 216; `S` 168; `R` 158; `K` 153; `E` 125; `P` 85; `O` 74; `F` 69; `L` 55; `B` 53 | `Proto-Omotic-VNC` → `VNC → VːC[+voiced]` | yes ("class letters") |
| 19 | Feature matrix after a host (`C[+voice]`) | 661 lines (7.2%); 1,694 matrices parsed with a host | `Proto-Omotic-VNC` | yes |
| 20 | Feature-only focus (`[+voice]` alone) | 43 lines (0.5%); 90 bare matrices and 15 rules with a bare matrix as a stage, parsed | `[-stress]` is a common env (31 rules) | yes |
| 21 | Tone-valued features (`tone:55`) | 68 raw lines (0.7%) have a matrix without a leading `+`/`-`; parsed: 312 `tone:55`, 199 `tone:11` (tone is rewritten at parse) | `config/parser/feature_mappings.yml` kind `tone` | no |
| 22 | Stress mark `”` (U+201D) | 196 lines have `”` with no opening `“` (2.1%, likely stress); 521 lines contain `”` at all, including prose quotes | `Hiw-”V` → `”V → ə / _CV` | no |
| 23 | Correspondence-series index (`s₁`, `x₂`) | 188 lines with any subscript digit (2.0%); 102 on lowercase segments | `Proto-Omotic-dz-ʃ-tʃ` | yes |
| 24 | Positional slot (`C₁`, `C₂`) | 41 on class letters | `Proto-Chamic-C1C2` → `C₁C₂ → C₂` | yes |
| 25 | Identity subscript (`V₀`) | 49 (0.5%) | `Chamorro-V0V0` → `V₀V₀ → V₀` | yes |
| 26 | Collective subscript (`Hₓ`, `sₓ`) | 16 (0.2%) | `Bench-sx` → `sₓ → ʃ` | yes |
| 27 | Nth subscript (`Vₙ`) | 5 | `Comanche-s` → `s → ∅ / Vₙ_` | yes |
| 28 | Free variation `a~b` | 238 (2.6%) | `Saigon-Vietnamese-β,w` → `{β,w} → bj~vj~v` | no |
| 29 | Ellipsis `…` / `(…X)` | 86 (0.9%); 10 with `(…` | `Proto-Kypchak-b…n` → `b…n → m…n`; `Kuskokwim-Yup’ik-C` → `C → Cː / _V(…V) except in #U` | no |
| 30 | Retroflex / emphatic dot on class letter (`C̣`) | 21 | `Colloquial-Tamil-iː-eː` → `… / {m,v,p}_C̣` | no |
| 31 | Ejective / apostrophe `ʼ ' ’` | 390 (4.2%) | `Proto-Abazgi-zʷʲ-tsʷʲʼ-dzʷʲ` | no |
| 32 | Prefixed tone superscript `ⁿ` | 41 (0.4%) | `Miami-Illinois-S` → `S → ⁿS / #NV_ (sporadic)` | no |
| 33 | Identity exception `! C = ɡw` | 50 lines with `=` | `Egypto-Berber-CVʕ` → `CVʕ → ħʔ / ! C = ɡw` | no |
| 34 | Reconstruction star `*` (and null `*`) | 144 (1.6%) | `Middle-Vietnamese-t*ʰ-d-ɡ` | no |
| 35 | Metathesis marker `&` | 2 | `Karamiananen-s_4` → `s → c& _ …` | no |
| 36 | Prose conditions (`if`, `when`, `unless`, `near`, `medial`, …) | 674 contain trigger words (7.3%); parsed into `position` (127) or `comment` | `Blin-t` → `t → r / medially` | no |
| 37 | Uncertainty / `sporadic` | 414 rules flagged; `?` appears in 296 raw lines | `Egypto-Berber-qu` → `qu → w / _{f,s} (sporadic)` | no |
| 38 | Dialect scope | 14 `dialect` keys parsed; 66 raw lines name a dialect or region | `Iraqi-Arabic-ɡʲ` | no |
| 39 | Rule comment (`;`, glosses, quoted prose) | 1,366 rules with `comment`; 81 raw lines with `;`; 328 with `“…”` | `Proto-North-Erythrean-$VC$` | no |
| 40 | Leading em dash list marker `—` | 265 (2.9%) | `Spanish-—-Vdz` → `— Vdz → ∅ / …` | no |
| 41 | Whole-line prose / no rule | 62 skipped rules, plus lines with empty `stages` | `skip_rules` in [`parser_config.yml`](../../config/parser/parser_config.yml) | no |
| 42 | Skipped sections | 58 sections (`skip_sections`) | [`parser_config.yml`](../../config/parser/parser_config.yml) | no |
| 43 | Section citation and comments | per section, from first and later non-`schg` `<p>` | [`parser.py`](../../src/conlanger/ingest/parser.py) `parse()` | no |

Constructs that **look** frequent but are not: `+` as a boundary appears outside `[…]` in only 2 raw lines (the 447 raw lines with `+` are matrix polarity). The `//` token appears in 7 raw lines, and all 7 are `https://` links in prose, not environment shorthand. The legacy `//` handling is therefore driven by prose phrases, not by Index notation.

### Rough difficulty tiers (parsed fields, 9,139 non-skipped rules)

| Tier | Contents | Rules | Share |
| --- | --- | --- | --- |
| T1 | Only literals, sets, optional parts, class letters, boundaries, `_` | 6,380 | 69.8% |
| T2 | Adds matrices, subscripts, stress, `~`, `…`, `*`, `?`, `=` | 1,319 | 14.4% |
| T3 | Has prose-derived `position`/`dialect`, `comment`, `sporadic`, or trigger words | 1,440 | 15.8% |

Heuristic, not exact. T3 is deliberately broad: a rule with only a `comment` counts as T3 even if its fields are plain.

Naive split check: splitting `raw` on `→`, then the last piece on the first `/` and then `!`, reproduces the legacy `stages`/`env`/`exception` for **6,343 of 9,139** (69.4%) non-skipped rules. The other 30.6% depend on at least one legacy pass (overlays, gloss strip, stress, prose, flatten, feature/IPA mapping, else-resolution). The legacy parser documents the order in [`index-diachronica-parser.md`](../../docs/system/index-diachronica-parser.md) and implements it in `parse_rule_string` ([`parser.py`](../../src/conlanger/ingest/parser.py)).

Owner overlays touch **647** active rules directly: 146 `index_corrections.yml` entries and 621 `manual_mappings` hits over 506 rules (`diagnostics/parse/manual_mappings_matched_rules.csv`). Those overlays are plain data and carry over unchanged.

---

## Q2. Schema sketch

Design rules, taken from [0057](../items/0057-decision-structured-rules-side-by-side.md) and the [GLOSSARY](../../GLOSSARY.md):

- Applier-neutral: no ASCA field names, no colon matrices, no `∅`-as-ASCA-syntax.
- `raw`, `rule_id`, `source`, `status`, `comment`, `sporadic` keep their current meaning.
- Keep the term **`stages`**. Use **`slots`** for the aligned parallel items inside a stage. The glossary already calls the same idea "parallel tokens" and "field tokens"; "column" is ambiguous (0057 uses it for a whole stage), so avoid it.
- One pydantic discriminated union on `kind` for segments.
- Extra keys forbidden, as on today's `IndexRule` (`extra="forbid"`).

Sketch only (not production code):

```python
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Suffix(Strict):                       # ː ʷ ʱ ˤ … ; optional=True for a(ː)
    text: str
    optional: bool = False

class Feature(Strict):                      # Index names; applier names resolved at compile
    name: str                               # voiced, stress, tone, …
    value: str                              # "+", "-", "α", or "55" for tone

class Subscript(Strict):                    # the four glossary subscript uses
    kind: Literal["series", "slot", "identity", "collective", "nth"]
    index: int | str | None = None          # 1, 2 … ; 0 for identity ; "n"/"x" otherwise

class AtomMixin(Strict):
    suffixes: list[Suffix] = []
    subscript: Subscript | None = None
    matrix: list[Feature] | None = None
    stressed: bool | None = None            # ” mark; becomes [+stress] at compile

class Literal_(AtomMixin):    kind: Literal["literal"] = "literal";   text: str
class ClassRef(AtomMixin):    kind: Literal["class"] = "class";       letter: str       # C V N S Ḱ …
class MatrixOnly(Strict):     kind: Literal["matrix"] = "matrix";     matrix: list[Feature]
class Null(Strict):           kind: Literal["null"] = "null"
class Boundary(Strict):       kind: Literal["boundary"] = "boundary"; mark: Literal["word", "stem", "syllable"]
class SyllableRef(Strict):    kind: Literal["syllable"] = "syllable"; matrix: list[Feature] | None = None   # U
class Focus(Strict):          kind: Literal["focus"] = "focus"                              # _
class SetSeg(Strict):         kind: Literal["set"] = "set";           members: list["Seq"]  # nested sets allowed
class OptionalSeg(Strict):    kind: Literal["optional"] = "optional"; items: "Seq"
class Gap(Strict):            kind: Literal["gap"] = "gap";           repeat_of: "Segment | None" = None   # … and (…V)
class Variation(Strict):      kind: Literal["variation"] = "variation"; alternatives: list["Seq"]          # a~b

Segment = Annotated[
    Literal_ | ClassRef | MatrixOnly | Null | Boundary | SyllableRef | Focus
    | SetSeg | OptionalSeg | Gap | Variation,
    Field(discriminator="kind"),
]
Seq = list[Segment]                         # ordered run, e.g. "tʃ" or "VNC"

class Stage(Strict):
    slots: list[Seq]                        # parallel items; one slot for most rules

class Binding(Strict):                      # `! C = ɡw`
    host: Segment
    equals: list[Seq]

class Context(Strict):                      # replaces IndexContext (ADR-0017)
    patterns: list[Seq] = []                # OR-joined; each has one Focus
    bindings: list[Binding] = []
    position: dict[str, bool | list[Seq]] | None = None   # medial, in, near, adjacent_to, penult
    dialect: bool | str | list[str] | None = None

class StructuredRule(Strict):
    rule_id: str
    source: str
    raw: str
    stages: list[Stage]
    env: Context | None = None
    exception: Context | None = None
    comment: str | None = None
    sporadic: bool | None = None
    status: Literal["skipped"] | None = None

class StructuredSection(Strict):
    section: str; index: str
    citation: str | None = None
    comments: list[str] | None = None
    rules: list[StructuredRule] | None = None
    status: Literal["skipped"] | None = None

class StructuredIndex(Strict):
    name: str
    sections: list[StructuredSection]
```

How the sketch covers the inventory:

| Inventory # | Model element |
| --- | --- |
| 1–3 | `stages` list of `Stage`; `Stage.slots` for parallel items; chain expansion stays at compile ([`chains.py`](../../src/conlanger/compile/tools/asca/chains.py) is the legacy equivalent) |
| 4–6 | `env`, `exception` as `Context`; `else` resolves at parse to a complementary `exception`, as legacy pass F1 does (`resolve_catch_all_else_rules`) |
| 7–10 | `Literal_.text` plus `suffixes`; `OptionalSeg` for general `(X)` |
| 11–12 | `SetSeg.members`; nesting is native, so `flatten_nested_sets` is a **compile**-time concern only (ASCA rejects nested same-type braces, [`flatten_nested_sets.py`](../../src/conlanger/ingest/utils/flatten_nested_sets.py)) |
| 13–17 | `Null`, `Boundary`, `SyllableRef`, `Focus` |
| 18–21 | `ClassRef`, `matrix`, `MatrixOnly`, `Feature` |
| 22 | `stressed` flag on atoms |
| 23–27 | `Subscript` with five `kind` values (the glossary's four uses, with `nth` split from `slot`) |
| 28–30, 32 | `Variation`, `Gap`; `C̣` and `ⁿ` ride on `suffixes` or `Literal_.text` |
| 33 | `Context.bindings` |
| 34–35 | open — see Open questions |
| 36–38 | `Context.position`, `Context.dialect`; `sporadic` on the rule |
| 39–43 | `comment`, `citation`, `status` as today |

### What each `Segment` kind is for

The sketch uses **`Literal_`** (underscore) for the segment class. Do not confuse it with Python's `typing.Literal`, which only fixes string values like `kind: "literal"`.

- **`Literal_`**: concrete Index spelling — IPA letters, punctuation that belongs on the segment (`ʼ`), and **digraph or trigraph spellings written as one Index token** (see below). Modifiers ride on **`AtomMixin`**: `suffixes` (`ː`, `ʷ`, `ʲ`, …), `subscript`, `matrix`, `stressed`.
- **`ClassRef`**: a class letter (`C`, `V`, …) with the same optional modifiers on the host.
- **`MatrixOnly`**: a bare feature matrix with no segment host (`[+stress]` in env).
- **`Null`**, **`Boundary`**, **`SyllableRef`**, **`Focus`**: `∅`, `#`/`$`/`%`, `U`, and `_`.
- **`SetSeg`**, **`OptionalSeg`**, **`Variation`**, **`Gap`**: `{a,b}`, `(X)`, `a~b`, `…` / `(…V)`.

A **`Seq`** is an ordered run of segments inside **one parallel slot** (one legacy **field token** after space-splitting outside groupers). Example: `VNC` is three `ClassRef`s; `dz` in `dz ʃ tʃ` is usually one `Literal_` with `text: "dz"`, not two letters, because Index spaces mark **parallel alignment**, not phoneme boundaries ([GLOSSARY](../../GLOSSARY.md) **Parallel tokens**, **Inter-segment whitespace**; spike [0040](./0040-inter-segment-whitespace-phoneme-boundaries.md)).

### Digraphs and trigraphs (no separate segment kind)

Index does not define a "multigraph" type. Affricates and similar (**`dz`**, **`tʃ`**, **`ts`**, **`ɡw`**, **`tsʷʲʼ`**, …) appear in the corpus as **opaque spellings** in inventory row **#7**. In this model they are normally a single **`Literal_`** whose `text` holds the full grapheme cluster, with length and secondary articulation in **`suffixes`** when Index writes them separately (for example `text: "t"` plus suffix `ʃ`, versus `text: "tʃ"` — the tokenizer should follow the HTML line and match legacy **field-token** boundaries for parity).

There is **no** phoneme inventory or ASCA cardinal table in the YAML SoT. Ties such as `t͡ʃ` versus untied `tʃ` are an **applier compile** concern (ASCA trie/cardinals; see spike 0040), not a reason to add a `Digraph` segment kind. If the same surface spelling must sometimes mean two segments, that is a **`Seq` of two `Literal_`s**; record the choice in parse diagnostics when it is ambiguous.

Compact YAML. Fully tagged segments will be much larger than today's 1.78 MB file. Recommend a custom serializer: a plain `Literal_` (no suffixes, subscript, or matrix) writes as a bare string, and everything else as a mapping. The owner should confirm this trade between uniformity and readability/ML ergonomics.

Example (`Proto-Omotic-aː`, `a(ː) → e(ː) / _{ʕ,q}$`):

```yaml
- rule_id: Proto-Omotic-aː
  raw: "a(ː) → e(ː) / _{ʕ,q}$"
  stages:
    - slots: [[{kind: literal, text: a, suffixes: [{text: ː, optional: true}]}]]
    - slots: [[{kind: literal, text: e, suffixes: [{text: ː, optional: true}]}]]
  env:
    patterns:
      - - {kind: focus}
        - {kind: set, members: [[ʕ], [q]]}
        - {kind: boundary, mark: stem}
```

Two decisions the schema forces:

1. **Feature names.** Legacy `config/parser/feature_mappings.yml` rewrites Index names to ASCA names at parse (for example `voiced → voice`, `short → [-long]`, tone → `tone:N`; see `normalize_feature_matrices_in_field` in [`mappings.py`](../../src/conlanger/ingest/models/mappings.py)). That bakes ASCA names into the "applier-neutral" index. To stay neutral, the structured stack should store Index names and apply the same file at **compile**. That changes when the file is read, not the file.
2. **IPA mappings.** `config/parser/ipa_mappings.yml` fixes characters (for example precomposed `ã` to `a` + tilde) and is project phonology, not ASCA syntax. It can stay at parse.

---

## Q3. Package layout, scripts, paths, docs

### Packages

New top-level package so import-linter can enforce isolation:

```text
src/conlanger/structured/
  models/    segments.py  contexts.py  rule.py  document.py
  config/    loaders.py                     # own models; reads shared YAML
  parse/     html_source.py  overlays.py  lexer.py  grammar.py
             prose.py  section_policy.py  build.py
  render/    legacy_strings.py             # StructuredRule → string stages/env/exception (Option A)
  io.py                                     # YAML read/write for structured docs
```

Phase 1 (Option **A**): no `structured/compile/` package yet — ASCA compile stays in `conlanger.compile`, invoked from a script after render. A later phase may add native compile (Option C) under `structured/compile/` or fold render into compile at cutover.

Add a second import-linter contract in [`pyproject.toml`](../../pyproject.toml): `conlanger.structured` must not import `conlanger.ingest` or `conlanger.compile`, and the reverse. The existing contract (`conlanger.ingest` and `conlanger.compile` independent) stays until cutover. **Option A:** the **script** `compile_structured_rules` (outside those packages) may import both `structured` and `compile`; keep the adapter at that seam so `structured` stays isolated.

### Scripts (`[project.scripts]` in `pyproject.toml`; rule file requires scripts under `src/conlanger/scripts/`)

| Command | Module | Role |
| --- | --- | --- |
| `create_structured_index` | `scripts/create_structured_index.py` | HTML + shared config → `data/diachronica/index_diachronica_structured.yml` |
| `compile_structured_rules` | `scripts/compile_structured_rules.py` | structured YAML → render to legacy-shaped rules → existing compile → `diagnostics/structured/compile/asca_rules.yml` |
| `validate_rules` (reused, new flags) | existing | `--compiled-in` and `--inventory-dir` already exist; point both at `diagnostics/structured/…` |
| `compare_structured_parity` | `scripts/compare_structured_parity.py` | legacy vs structured: ids, `raw`, `source`, ok alignment, line equality |

Defaults live in [`pipeline_defaults.py`](../../src/conlanger/scripts/pipeline_defaults.py) today (`DEFAULT_HTML`, `DEFAULT_YAML`, `DEFAULT_INVENTORY_DIR`, …). Add structured constants in a new file in `structured/` rather than editing that shared module.

### YAML and diagnostics paths

| Artifact | Path |
| --- | --- |
| Structured index | `data/diachronica/index_diachronica_structured.yml` (per 0057) |
| Parse diagnostics | `diagnostics/structured/parse/` |
| Compiled rules | `diagnostics/structured/compile/asca_rules.yml` (same v4 shape, [schema](../../docs/system/asca-rules-yaml-schema.md)) |
| Inventory | `diagnostics/structured/inventory/` (so the legacy changelog is not appended to) |

### Isolated docs (new files only)

Following 0057 ("dedicated files, clearly labeled"):

- `docs/system/structured-rules-overview.md` — replacement implementation, status, how it differs from legacy.
- `docs/system/structured-rules-schema.md` — the schema from Q2.
- `docs/system/structured-rules-parse.md` — pass order, config reads, tiers.
- `docs/system/structured-rules-compile.md` — ASCA rendering and cross-field passes.
- `docs/adr/0019-structured-rules-replace-string-stages.md` — records that `stages` becomes typed. This is needed because [ADR-0011](../../docs/adr/0011-index-rule-stages.md) and the glossary entry **Stages** both say "opaque strings … not a structured segment object".
- Tests under `tests/conlanger/structured/`, mirrored to the package layout. Gate: 95% total and 85% per file ([`python-quality-gates.mdc`](../../.cursor/rules/python-quality-gates.mdc)).

One link row in [`docs/SYSTEM.md`](../../docs/SYSTEM.md) and [`CONTEXT.md`](../../CONTEXT.md) is the only legacy-doc edit proposed; label it "replacement implementation (in development)".

---

## Q4. Reused inputs and config (zero reuse of ingest/compile Python)

### Files read by the legacy loaders, and whether the structured stack reads them

| Path | Legacy reader | Content | Structured stack |
| --- | --- | --- | --- |
| `data/diachronica/index_diachronica.html` | `pipeline_defaults.DEFAULT_HTML`, `create_index --html` | 9,201 `schg` lines | **Reuse** (same file) |
| `config/parser/parser_config.yml` | `load_parser_config` ([`config_loaders.py`](../../src/conlanger/scripts/config_loaders.py) lines 192–215) | keys `ipa_mappings_confidence`, `series_expansions`, `section_mappings`, `skip_sections`, `skip_rules` | **Reuse**; new loader |
| `config/parser/manual_mappings.yml` | same | owner substring/regex rewrites, definition order | **Reuse** |
| `config/parser/ipa_mappings.yml` | same | IPA character fixes with `confidence` | **Reuse** |
| `config/parser/feature_mappings.yml` | same | Index→ASCA feature names (kinds `rename`, `rename_invert`, `rename_polarity`, `bundle`, `tone`) | **Reuse**; apply at compile (see Q2) |
| `config/parser/index_corrections.yml` | same | 146 per-rule corrected lines | **Reuse** |
| `config/compile/asca/compiler_config.yml` | `load_compiler_config` (lines 262–292) | `seed`, `sample_*`, `position_templates`, `series_mappings` | **Reuse** at compile |
| `config/compile/asca/group_mappings.yml` | same | class letter → ASCA grouping | **Reuse** at compile |
| `tests/fixtures/asca_probe_words.wsca` | `DEFAULT_PROBE` | validate probe words | **Reuse** |
| `lib/bin/asca` | `validation_cli.fork_asca_command` | ASCA 0.10.3 fork | **Reuse** (a binary, not repo Python) |

### Files not to read

| Path | Why |
| --- | --- |
| `config/pipeline/compiler_config.yml`, `config/pipeline/group_mappings.yml` | Duplicate profile for pipeline use; only reached with an explicit `--compiler-config`. `group_mappings.yml` is a byte-for-byte copy of the `compile/asca` one (`diff -r` reports only the header comment and three `sample_*` lines in `compiler_config.yml`). |
| `data/diachronica/index_diachronica.yml` | Legacy output. Use only as the **oracle** in the parity script. |
| `data/diachronica/Abbreviations.txt`, `index_diachronica_sections.csv` | No source file reads them; only notebook `05_01` reads the CSV. |

### Python that cannot be reused, and why it matters

The legacy loaders return Python models that live inside the packages to be isolated. `ParserConfig`, `ManualMapping`, `FeatureMapping`, `IpaMapping` live in [`ingest/models/mappings.py`](../../src/conlanger/ingest/models/mappings.py); `CompilerConfig` lives in [`compile/models/config.py`](../../src/conlanger/compile/models/config.py). The structured stack needs its own models and loaders (about 250 lines) over the same YAML. It also has to rewrite helpers that are currently shared in `conlanger.utils`:

- HTML load and text extraction: `load_html_document`, `normalize_sub_tags`, `extract_element_text`, `parse_section_heading` in [`utils/parsing.py`](../../src/conlanger/utils/parsing.py) (about 60–100 lines to redo).
- `BracketScanner` in [`utils/bracket_scanner.py`](../../src/conlanger/utils/bracket_scanner.py) is not needed: a real tokenizer replaces it.
- Gloss and uncertainty helpers in [`utils/gloss.py`](../../src/conlanger/utils/gloss.py) (347 lines).
- `section_index_prefixes` in [`ingest/utils/series.py`](../../src/conlanger/ingest/utils/series.py) (used for longest-prefix section maps in both `ParserConfig` and `CompilerConfig`).

**Parity risk if `raw` and `source` differ.** The legacy rule `source` is `<html name>:<lxml sourceline>` (see `parse_rule_element`; compiled output shows `index_diachronica.html:956`). Keep **lxml** for the HTML tree so `source` and `raw` match. Make "`raw` and `source` equal for all 9,201 rules" the first parity check; it is cheap and removes a whole class of noise.

---

## Q5. What changes in compile, validate, inventory

### Compile (largest change)

Legacy compile is string-based end to end:

- `DiachronicSeries` ([`compile/models/rules.py`](../../src/conlanger/compile/models/rules.py) lines 251–300) walks `section["rules"]`, calls `normalize_index_rule_tilde_fields`, `materialize_index_rule_env_exception`, then `expand_chained_index_rule`, then builds a `SoundChangeRule` from strings.
- `RuleInput/RuleOutput/RuleEnv` ([`compile_fields.py`](../../src/conlanger/compile/models/compile_fields.py)) parse those strings into `FieldToken` tuples ([`field_tokens.py`](../../src/conlanger/compile/tools/field_tokens.py)) using bracket scanning.
- `compile_asca_rule_field_strings` ([`pipeline.py`](../../src/conlanger/compile/tools/asca/pipeline.py)) runs roughly 25 ordered passes: per-field passes before subscripts, cross-field passes (identity exceptions, subscript references), then more per-field passes. The compile package is 4,962 lines (`wc -l`) and `tools/asca/` has 36 Python modules.

For structured YAML there are three options.

| Option | What | Cost (judgment) | Effect on rules |
| --- | --- | --- | --- |
| **A. Render back to legacy strings (chosen for phase 1)** | `structured.render.legacy_strings`: structured → string `stages` / `env` / `exception` (and `IndexContext`-shaped dicts where legacy YAML uses mappings), then existing `DiachronicSeries` + `compile_rules` | 300–500 lines in `structured/`; **zero** new lines in `compile/` | Relaxes strict "zero reuse of compile" in 0057 **for the side-by-side period** only. Isolates **parse** in `structured/`; compile/validate/inventory behaviour stays legacy. Renderer must match legacy field-token boundaries (including digraph literals; see Q2). |
| **B. Port every pass to objects** | Re-express each of the ~35 transforms on `Segment` inside a new compile package | 3,000–5,000 lines | Highest fidelity of intent; slowest; high bug-compat risk. |
| **C. Per-segment ASCA render + a few structural passes (later / cutover)** | Each `Segment` renders to ASCA text with config; a small set of cross-field passes on objects: subscript references, identity exceptions, parallel-null and optional-output alternatives, syllable-position projection, group mappings, chain expansion | 1,500–2,500 lines | Replaces legacy compile input once the parser is cut over; many regex passes disappear because structure holds the facts. Defer until Option A parity is proved or legacy compile is deleted. |

**Owner decision (2026-12-13):** start with **Option A** to minimise compile, validate, and inventory churn.

Compile output keeps the **v4 `asca_rules.yml`** shape. Under Option A, use the **existing** writer path (`compile_rules` → [`compiled_rules_yaml.py`](../../src/conlanger/tools/compiled_rules_yaml.py)); validate and inventory need no code changes beyond neutral corrections loading and structured diagnostics paths. Option C would need a duplicate writer (about 200–300 lines) and the same multi-line YAML representer side effect as today.

### Validate (small change)

[`validate_rules.py`](../../src/conlanger/scripts/validate_rules.py) reads compiled YAML only and has `--compiled-in` and `--inventory-dir` flags. For a side-by-side run only two things need work:

1. It calls `load_parser_config()` (line 140) to get `corrections` for the "Corrections" summary section. Replace with a neutral reader of `index_corrections.yml` that returns the set of ids.
2. Default paths: structured runs must use `diagnostics/structured/inventory/` or they will append to the legacy `rule-inventory-changelog.csv`.

### Inventory (medium, deferred)

[`tools/index_inventory.py`](../../src/conlanger/tools/index_inventory.py) is 1,800 lines. The validate-from-disk path (`iter_validated_compiled_rules`, `_asca_validation_row`, CSV and summary writers) is generic. The compile-bound parts (`compile_index_rule`, `iter_compiled_index_rules`, `iter_index_rule_inventory_bundles`) import `DiachronicSeries` and `SoundChangeRule`. [`appliers/asca.py`](../../src/conlanger/appliers/asca.py) also imports `DiachronicSeries`. So today even the validate path imports the legacy compile package transitively. That is acceptable during side-by-side work. At cutover, the shared validate code needs a neutral home.

One thing to confirm before relying on `--field-isolation` for structured output: in the disk path, `_validation_rows_for_compiled_rule_entry` builds `InventoryTarget` objects without `field_rule` (about lines 1279–1284), and `build_field_isolation_row` returns all-`None` checks when `field_rule` is `None` (about lines 850–877). I read this in code and did not run it. If it is correct, field isolation from `asca_rules.yml` is already degraded for legacy as well.

### Path to ≥ 95% validate `ok` parity

Baseline from the committed inventory ([`rule-inventory-summary.md`](../../diagnostics/inventory/rule-inventory-summary.md)): 9,484 rows; OK 9,231 (97.3%); fail 192 (2.0%); skipped 61 (0.6%). Compiled output has 8,614 rule entries in 656 compiled sections: 7,964 single, 416 `alternatives`, 171 `steps`, 61 skipped, 2 `compile_error`.

"≥ 95% `ok` alignment" in 0057 can mean three different things. Pick one before starting:

| Definition | What it measures | Weakness |
| --- | --- | --- |
| M1: structured `ok` rate ≥ 95% | absolute rate | legacy is 97.3%, so a 2-point regression (about 190 rows) still passes |
| M2: of rules `ok` in legacy, ≥ 95% are `ok` in structured | regression rate | does not detect new passes |
| M3: row-level agreement of `ok` state on the join `(rule_id, step_idx, alt_idx)` | symmetric agreement | needs identical row fan-out, which is hard until compile matches |

Recommendation: gate on **M2 plus M1 (≥ legacy − 1 point)**, and track **exact compiled-line equality** (the `rule` column of the inventory CSV) as a separate non-gating number. Rationale: `ok` only tells you ASCA accepted the line. A rule that loses an environment still passes.

Suggested sequence, each step ending with a parity report:

1. **Foundations:** HTML, config loaders, overlays, section/skip policy. Gate: `rule_id`, section `index`/`name`, `raw`, `source`, `status` equal for 100% of rules.
2. **Tier 1 grammar** (about 70% of rules): spine split, env/exception split, literals (incl. digraph/trigraph `Literal_.text`), sets, optional, class letters, boundaries, `_`. Extend **legacy-string renderer** for the same kinds.
3. **Tier 2** (to about 84%): matrices, subscripts, stress, `~`, `…`, nested sets, identity exceptions — renderer coverage.
4. **Tier 3** (to about 100%): gloss strip, `sporadic`, stress and conditional prose, `position`, `dialect`, `else` — renderer + structured `Context`.
5. `compile_structured_rules` → legacy compile; validate unchanged flags; parity report; burn down regressions.

Expected landing (judgment, not measured): M2 ≥ 95% is reachable at the end of step 4 with most, not all, prose handled. A shortcut exists — move unparsed prose into `comment` and leave `env` empty — and it validates, but it changes meaning. Each such fallback should be logged in a parse diagnostic so it counts against the quality number, not as a pass.

---

## Q6. How hard is byte-identical `asca_rules.yml`?

0057 asks for an estimate of byte-identical output "vs parity A", but 0057 defines no item labelled "A" (it only has "Parity gate"). I read "parity A" as: the structured pipeline's `asca_rules.yml` equals the legacy `diagnostics/compile/asca_rules.yml` byte for byte. See Open questions.

**Judgment: high effort, low value as a gate.** Why:

- **One diff fails the file.** The file has 8,614 entries; the legacy YAML has idiosyncrasies in ordering and spacing. Every difference in any rule fails a byte comparison.
- **Pass order and quirks.** Legacy parse applies about 25 ordered string passes. Examples: manual mappings in definition order (`apply_manual_mappings`); IPA mappings applied longest-first by plain `str.replace` anywhere in the field (`normalize_ipa_in_field`); feature rewrites on regex inside `[...]`. A typed parser that applies IPA fixes per segment will differ whenever a legacy replacement crossed a segment edge or hit prose.
- **Compile quirks.** The compile order was fixed by spike 38 ("orders 2–5, 6–10" in [`pipeline.py`](../../src/conlanger/compile/tools/asca/pipeline.py) docstrings). A per-segment renderer reaches the same text in most cases, not all.
- **Randomness.** `SoundChangeRule` consumes `rng.random()` and `rng.randrange()` in a rule-order-dependent way ([`rules.py`](../../src/conlanger/compile/models/rules.py) `_skip_sporadic`, `compile_rule`). In the pipeline profile (`sample_*: true`) the output depends on the exact sequence of draws, so byte identity would need the structured stack to copy the legacy draw order. In the validate profile (`seed: 0`, `sample_alternatives: false`, [`compiler_config.yml`](../../config/compile/asca/compiler_config.yml)) alternatives fan out and the draws do not change which lines are written, so byte identity is at least well-defined there.
- **YAML writer.** The global string representer (see Q5) must be reproduced exactly.
- **Intended improvements count as diffs.** Any fix the structured stack makes becomes a deviation.

What is cheap: `rule_id`, `source`, section order and titles, entry shape, `status: skipped` lines (61 entries). What is hard: the 30% of rules that depend on legacy passes.

Recommendation: define parity as a **per-entry diff report** (equal / different / only-legacy / only-structured) plus a **deviation ledger** (a checked-in file of rule ids where the structured line is intentionally different, with a reason). Measure byte identity only in the validate profile. Treat a high equality rate (owner to set; my estimate of what is reachable with moderate effort is the low-to-mid 90s percent per rule, with the last few points costing much more) as a quality goal, not a cutover gate.

---

## Q7. Ordered migration checklist

Each step ends in a passing `uv run check` (tests, per-file coverage, ruff, import-linter) and a short parity note in the plan.

1. **Resolve** decision [0059](../items/0059-decision-structured-rules-phase1-gates.md). Write ADR `0019` from its Answer.
2. **Create the empty package** `conlanger/structured/` with models from Q2, and add the second import-linter contract. Add dedicated docs skeletons and the one-row links in `SYSTEM.md` and `CONTEXT.md`.
3. **Config models and loaders** over the shared `config/` files (Q4). Replace the `corrections` read in `validate_rules` with a neutral reader.
4. **HTML source and overlays** (lxml, section tree, `skip_sections`, `skip_rules`, corrections, manual mappings, section mappings, series expansions). Add `compare_structured_parity` with the identity gate (100% for `rule_id`, section, `raw`, `source`, `status`).
5. **Tokenizer and grammar** (Tier 1), then `create_structured_index`. Golden tests from the Q1 examples.
6. **Legacy-string renderer** (Tier 1) and **`compile_structured_rules`** (render → `compile_rules`), structured inventory defaults. First end-to-end parity report (M1, M2, line equality).
7. **Tier 2** parse and renderer (matrices, subscripts, stress, `~`, `…`, nested sets, identity exceptions).
8. **Tier 3** parse and renderer (gloss strip, `sporadic`, prose conditions, `position`, `dialect`, `else`; structured `Context` → legacy string or mapping shape).
9. **Alternatives and chains:** optional outputs, parallel nulls, chain expansion, `alt_idx`/`step_idx`, `sample_*` modes. Compare in validate profile first.
10. **Parity burn-down.** Fix regressions, record intentional deviations in the ledger. Check M2 ≥ 95% and M1 ≥ legacy − 1 point; record line equality.
11. **Consumers.** Update the three direct readers of the legacy YAML or parser: notebooks `05_01_apply_sound_changes.ipynb` and `07_01_explore_sound_change_rule_data.ipynb` (both name `index_diachronica.yml`), and [`sample_asca_guess_fixtures.py`](../../src/conlanger/scripts/sample_asca_guess_fixtures.py) (calls `IndexDiachronicaParser`). Add any new notebook paths.
12. **Decouple shared code from legacy packages.** Today `compile` still imports `ingest` at three sites: [`project_index_context.py`](../../src/conlanger/compile/project_index_context.py) line 10 (`IndexContext`), [`models/config.py`](../../src/conlanger/compile/models/config.py) line 7 (`section_index_prefixes`), [`tools/asca/series_mappings.py`](../../src/conlanger/compile/tools/asca/series_mappings.py) line 6 (`flatten_nested_sets`). [`utils/file_io.py`](../../src/conlanger/utils/file_io.py) line 9 and [`config_loaders.py`](../../src/conlanger/scripts/config_loaders.py) line 11 import `ingest.models.mappings`. Move or delete these first, or deleting `ingest` breaks `compile`.
13. **Cut over the source of truth.** Rename `index_diachronica_structured.yml` → `index_diachronica.yml` (and the structured diagnostics path to `diagnostics/`), after one more clean parity run. Delete the legacy parser: `src/conlanger/ingest/` (1,978 lines), its tests (`tests/conlanger/ingest/`, `tests/conlanger/tools/ingest/`, about 2,700 lines), `create_index` and its test, the `IndexRule`/`IndexContext` models, and the parse-only parts of `utils/` (`parsing.py` split functions, `gloss.py`, `bracket_scanner.py`). Update [`pipeline_defaults.py`](../../src/conlanger/scripts/pipeline_defaults.py).
14. **Decide the fate of legacy compile.** Option A kept it through side-by-side. After step 13 nothing should need string `stages` from ingest. Either adopt Option C native compile, or keep rendering to strings and retain legacy compile longer. If deleting compile: move generic validate code (`appliers/asca.py` validate path, inventory CSV/summary writers) to a neutral module first.
15. **Docs and glossary.** Fold the structured docs into the primary docs, update the glossary entry **Stages** and ADR-0011, remove the "replacement implementation" labels, and update `docs/SYSTEM.md`. Run `uv run check`; close item 0058's follow-ups.

---

## Owner decisions (recorded)

- **Compile for side-by-side (2026-12-13):** Option **A** — `structured.render.legacy_strings` plus existing `compile_rules` / `DiachronicSeries`; defer Option C native compile. See Q5.

## Open questions for the owner

**Tracked in decision [0059](../items/0059-decision-structured-rules-phase1-gates.md)** (resolve there; then write ADR 0019). Summaries:

1. **"Parity A".** 0057 does not define it. Does it mean byte-identical compiled YAML, per-rule line equality, or the `ok` metrics (M1–M3)? This spike assumes it means the first, and recommends gating on M1 + M2.
2. **Which `ok` metric gates cutover?** M1, M2, M3, or a combination (recommended: M2 plus M1 ≥ legacy − 1 point). See Q5.
3. **Is legacy compile deleted at cutover?** 0057 says delete the legacy *parser*. Phase 1 uses **Option A** (renderer + legacy compile). At cutover, either keep that pair or replace compile with Option C. Recommended default if Option A stuck: legacy compile remains until a deliberate Option C or render-only maintenance plan exists (step 14).
4. **Feature-name timing.** Apply `feature_mappings.yml` at compile (neutral YAML, recommended) or at parse (as legacy; faster parity, but keeps ASCA names in the index)?
5. **Compact vs uniform YAML.** Bare strings for plain literals, or always-tagged objects (see Q2)?
6. **Slot vocabulary.** Is `slots` acceptable, given 0057's "stage column" wording? It needs a glossary entry either way.
7. **`*` handling.** The star is both a reconstruction marker (`t*ʰ`, section 10 mapping strips `*C`) and an ASCA null in legacy compile (`_NULL_TOKENS` in [`parallel.py`](../../src/conlanger/compile/tools/asca/parallel.py)). Do we model "reconstructed" explicitly (not yet in the sketch)? Also unmodelled: `&` metathesis (2 rules) and `<…>` angle-bracket orthography (2 rules).
8. **Docs and tooling drift found while reading.** [`coding-standards.md`](../../docs/agents/coding-standards.md) and [`sound-change-applier.md`](../../docs/system/sound-change-applier.md) say `compile` must not import `ingest`, yet the three imports above exist and `uv run lint-imports` reports the contract "KEPT (1 ignored import)". I did not find out why the linter does not flag them. Also, [`index-diachronica-parser.md`](../../docs/system/index-diachronica-parser.md) names `ingest/utils/index_context_project.py`, which does not exist. Worth a separate fix, because the cutover plan (step 12) depends on the true dependency list.
9. **Does structured YAML need numeric ML ids later?** Out of scope per 0057; the schema leaves room (`Feature.name`, `ClassRef.letter`) but nothing is reserved.

## Sources

- Decision [0057](../items/0057-decision-structured-rules-side-by-side.md); plan [0003](../items/0003-plan-cleaned-rule-index.md); item [0058](../items/0058-spike-structured-rules-migration.md).
- [ADR-0011](../../docs/adr/0011-index-rule-stages.md), [ADR-0013](../../docs/adr/0013-parse-compile-validate.md), [ADR-0016](../../docs/adr/0016-parse-pipeline-order-and-raw-semantics.md), [ADR-0017](../../docs/adr/0017-structured-env-exception-indexcontext.md), [GLOSSARY.md](../../GLOSSARY.md), [docs/SYSTEM.md](../../docs/SYSTEM.md).
- Docs: [index-diachronica-parser.md](../../docs/system/index-diachronica-parser.md), [compile-rules.md](../../docs/system/compile-rules.md), [validate.md](../../docs/system/validate.md), [asca-rules-yaml-schema.md](../../docs/system/asca-rules-yaml-schema.md), [sound-change-applier.md](../../docs/system/sound-change-applier.md).
- Code: [`ingest/parser.py`](../../src/conlanger/ingest/parser.py), [`ingest/models/index_models.py`](../../src/conlanger/ingest/models/index_models.py), [`ingest/models/mappings.py`](../../src/conlanger/ingest/models/mappings.py), [`scripts/config_loaders.py`](../../src/conlanger/scripts/config_loaders.py), [`scripts/create_index.py`](../../src/conlanger/scripts/create_index.py), [`scripts/compile_rules.py`](../../src/conlanger/scripts/compile_rules.py), [`scripts/validate_rules.py`](../../src/conlanger/scripts/validate_rules.py), [`compile/models/rules.py`](../../src/conlanger/compile/models/rules.py), [`compile/tools/asca/pipeline.py`](../../src/conlanger/compile/tools/asca/pipeline.py), [`tools/index_inventory.py`](../../src/conlanger/tools/index_inventory.py), [`tools/compiled_rules_yaml.py`](../../src/conlanger/tools/compiled_rules_yaml.py), [`pyproject.toml`](../../pyproject.toml).
- Data: `data/diachronica/index_diachronica.html`, `data/diachronica/index_diachronica.yml`, `diagnostics/compile/asca_rules.yml`, `diagnostics/inventory/rule-inventory-summary.md`, `diagnostics/parse/manual_mappings_matched_rules.csv`, all files under `config/`.

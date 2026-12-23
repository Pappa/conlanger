Type: epic-duck:decision
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Close spike 0058 open questions: parity gates, schema edges, cutover policy, then ADR 0019.
Blocked by:

## Question

Before implementation of the side-by-side **StructuredRule** stack ([0057](0057-decision-structured-rules-side-by-side.md), sized in [0058](../spikes/0058-structured-rules-migration.md)), what exact policies apply for parity measurement, YAML shape, rare notations, and compile at cutover?

**Already recorded (not in scope for this ticket):** side-by-side compile uses **Option A** — `structured.render.legacy_strings` then existing `compile_rules` ([0058](../spikes/0058-structured-rules-migration.md) Owner decisions).

Resolve each item below. Spike **recommendations** are defaults when you want a fast path.

| # | Decide | Options (short) | Spike recommendation |
| --- | --- | --- | --- |
| 1 | Meaning of **“parity A”** in 0057 when comparing pipelines | (a) byte-identical `asca_rules.yml`; (b) per-entry `rule` column equality; (c) inventory **ok** metrics only | Treat “parity A” as (a) for diff reports; **do not** gate cutover on byte identity |
| 2 | **Cutover gate** on validate inventory | M1 absolute ≥95%; M2 regression ≥95%; M3 row agreement; combined | **M2 ≥95%** and **M1 ≥ legacy − 1 point** (legacy ≈97.3% OK) |
| 3 | **Legacy `conlanger.compile`** after parser cutover | Keep with Option A renderer; replace with Option C native compile; delete after neutral validate extraction | If Option A remains: **keep** legacy compile until a deliberate replacement plan |
| 4 | When to apply `config/parser/feature_mappings.yml` | At **parse** (legacy parity); at **compile** (applier-neutral YAML) | **Compile** |
| 5 | **YAML serialization** for plain literals | Bare string when a segment is a plain `Literal_`; always tagged objects | **Bare string** when plain; tagged when modifiers or non-literal kinds |
| 6 | Name for parallel items inside a **stage** | `slots` (spike); other term aligned with glossary | **`slots`** + glossary entry |
| 7 | Model **`*`**, **`&`**, **`<…>`** (144 / 2 / 2 rules) | Explicit segment or rule flags; prose/comment fallback; legacy-only at render | Explicit kinds or flags where feasible; document fallback for true prose |
| 8 | Confirm **Q3 proposals** (package `conlanger.structured`, script names, paths under `diagnostics/structured/`, doc filenames) | Accept as-is; revise listed renames | Accept unless implementation friction appears |

**Deferred (confirm only):** numeric ML feature ids on structured YAML remain **out of scope** ([0057](0057-decision-structured-rules-side-by-side.md)). **Docs/lint drift** (`compile` imports `ingest`, missing parser doc path) → separate hygiene **task**, not blocking this decision.

## Answer

1. **Parity reporting:** Side-by-side runs produce full validate-inventory diffs and per-rule `asca_rules.yml` comparisons. The **95%** thresholds below are **cutover gates**; any gap or intentional diff is recorded in a **deviation ledger** and requires **owner approval** before cutover (no silent waive).

2. **Cutover gates:** **≥95%** row agreement in **each** of `rule-inventory-success.csv`, `rule-inventory-error.csv`, and `rule-inventory-skipped.csv` (matched `rule_id`, legacy vs structured). **Additionally**, **≥95%** of rules must have **byte-identical** compiled entries in `asca_rules.yml` (per-rule, validate profile). Legacy IPA length (`ː`, `(ː)`) remains in opaque **stages** / rendered strings; there is **no** legacy `+long` migration gate — task **[0061](0061-task-length-mark-plus-long-feature.md)** is **`wontfix`** (see ADR [0019](../../docs/adr/0019-structured-rules-typed-stages.md)).

3. **Legacy compile (phase 1):** Work is limited to **parity with the legacy parser** and keeping parse → render → compile → validate working (**Option A**). Native structured compile (Option C), deleting legacy compile, and other compiler refactors go to plan **0003** **Not yet specified** — not phase 1.

4. **Feature mappings:** Split into parse-time `config/parser/feature_mappings.yml` and compile-time `config/compile/asca/feature_mappings.yml`. Task **[0060](0060-task-split-feature-mappings-parse-compile.md)** is a **hard dependency** before structured parser implementation (owner splits YAML).

5. **YAML serialization:** **Compact** form — plain **`literal`** (only **`value`**, no other atom fields) or **`null`** as bare string / YAML null in a slot; **omit `slots`** when a stage has a single slot (e.g. `stages: ["t", null]`). Tagged objects otherwise. Atom fields: **`value`**, **`modifiers`** (not `suffixes`), **`features`** (not `matrix`). Env tokens: **`_`**, **`#`**, **`$`**, **`%`** etc. instead of verbose boundary/focus kinds where they match Index meaning.

6. **Vocabulary:** Use **`slots`** per stage; glossary **Condensed rule** (ASCA) and **Slot** (structured index) added ([GLOSSARY.md](../../GLOSSARY.md)).

7. **Rare notations:** Explicit segment or rule flags for `*`, `&`, `<…>` where feasible; **comment** / prose fallback otherwise; document in structured parse docs.

8. **Layout:** Accept spike Q3 package, scripts, and `diagnostics/structured/` paths unless friction forces a small rename follow-up.

**Deferred:** Numeric ML feature ids → plan **0005** **Not yet specified** (not epic **0003**). **Length `ː` → `+long` on the legacy path:** task **[0061](0061-task-length-mark-plus-long-feature.md)** **`wontfix`** — structured parse may use **`modifiers`** / **`features`** for length without that migration; **hard dependency** before `conlanger.structured` parser work remains **[0060](0060-task-split-feature-mappings-parse-compile.md)** only.

## Resolution criteria

This decision is **`resolved`** when all of the following are true:

1. Rows **1–8** in the Question table have an explicit choice recorded in **Answer** (not “TBD”).
2. **ADR** [0019](../../docs/adr/0019-structured-rules-typed-stages.md) exists and matches the Answer (typed **`stages`** / **`Segment`** model, parity gates, Option A compile seam, YAML serialization rule, and any notation policy from row 7).
3. [0058](../spikes/0058-structured-rules-migration.md) **Open questions** are closed or pointed at this decision; **Owner decisions** lists anything new beyond Option A.
4. Plan [0003](0003-plan-cleaned-rule-index.md) **Not yet specified** no longer blocks implementation on these items.
5. Spike Q7 checklist step 1 (“Resolve decisions…”) can be marked done in plan notes or a follow-up task.

Do **not** require legacy compile deletion (row 3) or byte-identical `asca_rules.yml` (row 1) unless the owner explicitly chooses those options in **Answer**.

## Comments

- Opened 2026-12-14 from [0058](../spikes/0058-structured-rules-migration.md) **Open questions** and plan **0003** **Not yet specified**.
- ADR filename in criteria is provisional (`0019-structured-rules-typed-stages.md`); use the next free `docs/adr/` number if 0019 is taken when writing the ADR. _(Resolved as `0019-structured-rules-typed-stages.md`.)_
- Owner resolution completed 2026-12-14 (Q5 compact YAML, Q2 inventory + per-rule compile gates, tasks **0060** / **0061**).
- **0061** length migration marked **`wontfix`** 2026-12-14; structured parser gate is **0060** only (ADR-0019 updated).
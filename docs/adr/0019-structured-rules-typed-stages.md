# Structured rules: typed `stages`, compact YAML, and phase-1 parity gates

**Status (2026-12-23):** cutover is done ([0074](../../.backlog/items/0074-task-structured-sot-cutover-and-delete-legacy-parse.md)). The typed index is now `data/diachronica/index_diachronica.yml`, written by `create_index` and compiled by `compile_rules`. The legacy `conlanger.ingest` parser and the parity tooling are deleted. The approved deviations are listed in [0076](../../.backlog/items/0076-task-structured-parity-residual-diffs.md). The text below records the phase-1 decision, so its file, package, script, and type names are historical: `conlanger.structured` is now `conlanger.parse`, and `StructuredRule` is now `IndexRule`.

Side-by-side implementation adds **`index_diachronica_structured.yml`** whose corpus rules are **`StructuredRule`** objects: an ordered **`stages`** list of **typed segments**, not opaque Index strings ([ADR-0011](./0011-index-rule-stages.md) remains authoritative for the legacy file until cutover). Phase 1 compile stays **Option A** — `structured.render.legacy_strings` then existing `compile_rules` ([0057](../../.backlog/items/0057-decision-structured-rules-side-by-side.md), [0058](../../.backlog/spikes/0058-structured-rules-migration.md)). Cutover and native structured compile (Option C) are out of phase 1 ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)).

## Segment model

- Discriminated **`kind`** union (`literal`, `class`, `matrix`, `null`, `boundary`, `syllable`, `focus`, `set`, `optional`, `gap`, `variation`, …) with applier-neutral feature **`name`** / **`value`** on atoms.
- Field names on atoms: **`value`** (literal spelling), **`modifiers`** (length, secondary articulation, optional flag), **`features`** (distinctive-feature matrices), **`subscript`** (series, slot, identity, collective, nth).
- **`Stage`**: parallel **`slots`**, each slot an ordered sequence of segments. **Condensed rules** (ASCA terminology) have multiple slots; simple rules collapse structure (below).

## YAML serialization (compact)

1. **Plain literal** — a single `literal` with only **`value`** and no other atom fields — serializes as a **bare string** in a slot.
2. **`null`** — serializes as YAML **`null`** (not a string).
3. **Single-slot stages** — when a stage has exactly one slot, omit the `slots` wrapper: the stage is that slot’s sequence directly. Examples: `stages: ["t", null]` or `stages: [["t"], [null]]` when the outer form is a list of stages each being a slot seq; for the simplest single-step rules, `stages: ["t", "d"]` means one slot per stage with one plain literal each.
4. **Multi-slot stages** — use explicit `slots: [ [...], [...], ... ]`.
5. **Non-plain segments** — always tagged mappings with **`kind`**.
6. **Context / env patterns** — reuse Index tokens where unambiguous: **`_`** for focus, **`#`** / **`$`** / **`%`** for word / stem / syllable boundaries (instead of `{kind: boundary, …}`); richer position, dialect, and binding objects stay structured.

Custom dump/load code is required; size targets remain near legacy YAML order of magnitude for the Tier-1 corpus.

## Feature mappings and prerequisites

- Split **`config/parser/feature_mappings.yml`** (parse-time Index normalization) and **`config/compile/asca/feature_mappings.yml`** (ASCA targets) — task **0060**; **no structured package work until resolved**.
- Length **`ː`** → **`+long`** on the legacy path — task **0061** **`wontfix`** (2026-12-14): keep IPA **`ː`** / **`(ː)`** in legacy opaque **stages**; structured typed YAML may model length via **`modifiers`** / **`features`** without a legacy-string migration gate.

Structured parse stores **Index** feature names; compile applies compile-time mappings.

## Parity and cutover gates

Side-by-side tooling reports full diffs on validate inventory and `asca_rules.yml`. **Cutover** (replacing legacy parse as SoT) requires owner approval when any gate fails:

| Gate | Criterion |
| --- | --- |
| Inventory rows | **≥ 95%** identical rows in each of `rule-inventory-success.csv`, `rule-inventory-error.csv`, and `rule-inventory-skipped.csv` (legacy vs structured runs, matched `rule_id`). |
| Compiled rules | **≥ 95%** of rules have **byte-identical** compiled entries in `asca_rules.yml` (per-rule comparison, validate profile). |
| Documentation | Every shortfall or intentional diff is recorded in a **deviation ledger** and approved by the owner. |

Phase 1 scope is legacy-parser parity and a working parse → render → compile → validate path. Deleting legacy **`conlanger.compile`**, Option C native compile, and further compiler refactors stay on plan **0003** **Not yet specified**.

## Rare notations

Model `*`, `&`, and `<…>` with explicit segment or rule flags where feasible; otherwise prose **`comment`** fallback and legacy render parity. Reconstruction `*` is not conflated with compile null tokens.

## Package and docs (phase 1)

Accept spike **Q3** layout unless implementation friction forces a small follow-up rename: package **`conlanger.structured`**, scripts `create_structured_index`, `compile_structured_rules`, `compare_structured_parity`, artifacts under `diagnostics/structured/`, dedicated docs under `docs/system/structured-rules-*.md`. Import-linter isolates **`structured`** from **`ingest`** and **`compile`**; the compile script may import both at the seam.

Numeric ML feature ids on structured YAML are **out of scope** for plan **0003** (see plan **0005**).

## Considered options

- **Opaque string `stages` only (legacy)** — proven, but blocks scalable typed correction and ML-friendly SoT.
- **Always-tagged YAML** — uniform but much larger files; rejected for literals/nulls and single-slot stages.
- **Option C compile first** — fewer moving parts at compile, but large rewrite before parity signal; deferred.

## Consequences

- Glossary gains **Condensed rule** and **Slot**; legacy **Stages** entry still describes the current `index_diachronica.yml` until cutover.
- ADR-0011 and glossary **Stages** will need amendment at cutover when the structured file becomes SoT.
- Deviation ledger becomes a required artifact for structured parity burn-down.
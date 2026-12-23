# Index rules use typed `stages` in compact YAML

The rule index, `data/diachronica/index_diachronica.yml`, is written by `create_index` and compiled by `compile_rules`. Each index rule is an **`IndexRule`** whose ordered **`stages`** list ([ADR-0011](./0011-index-rule-stages.md)) holds **typed segments**, not opaque Index strings. The field reference is [rule-index-schema.md](../system/rule-index-schema.md); the types are in `conlanger.parse.models`.

Compile works on strings: `conlanger.parse.render` renders the typed rules to Index-shaped strings, and compile reads those.

## Segment model

- Discriminated **`kind`** union (`literal`, `class`, `matrix`, `null`, `boundary`, `syllable`, `focus`, `set`, `optional`, `gap`, `variation`) with applier-neutral feature **`name`** / **`value`** on atoms.
- Field names on atoms: **`value`** (literal spelling), **`modifiers`** (length, secondary articulation, optional flag), **`features`** (distinctive-feature matrices), **`subscript`** (series, slot, identity, collective, nth).
- **`Stage`**: parallel **`slots`**, each slot an ordered sequence of segments. **Condensed rules** (ASCA terminology) have multiple slots; simple rules collapse the structure (below).

## YAML serialization (compact)

1. **Plain literal**: a single `literal` with only **`value`** and no other atom fields serializes as a **bare string** in a slot.
2. **`null`** serializes as YAML **`null`** (not a string).
3. **Single-slot stages**: when a stage has exactly one slot, the `slots` wrapper is omitted and the stage is that slot's sequence directly. For example, `stages: ["t", "d"]` means one slot per stage with one plain literal each.
4. **Multi-slot stages** use explicit `slots: [ [...], [...], ... ]`.
5. **Non-plain segments** are always tagged mappings with **`kind`**.
6. **Context / env patterns** reuse Index tokens where unambiguous: **`_`** for focus, **`#`** / **`$`** / **`%`** for word / stem / syllable boundaries (instead of `{kind: boundary, …}`). Richer position, dialect, and binding objects stay structured.

Custom dump/load code (`conlanger.parse.io`) keeps the file compact.

## Feature mappings

- Index feature-name normalization (`config/parser/feature_mappings.yml`) and ASCA targets (`config/compile/asca/feature_mappings.yml`) are separate files.
- The index stores **Index** feature names. The parser mappings apply when rules are rendered to strings for compile, and compile then applies the ASCA mappings.
- Length **`ː`** / **`(ː)`** stays in IPA form. Typed segments may model length through **`modifiers`** or **`features`**.

## Rare notations

`*`, `&`, and `<…>` are modelled with explicit segment or rule flags where feasible; otherwise they fall back to prose in **`comment`**. Reconstruction `*` is not the same as a compile null token.

## Considered options

- **Opaque string `stages`**: blocks scalable typed correction and an ML-friendly source of truth.
- **Always-tagged YAML**: uniform but much larger files; rejected for literals, nulls, and single-slot stages.
- **Compile directly from typed segments**: fewer moving parts at compile, but a large rewrite of the compiler. Compiling from rendered strings keeps the string compiler; native compile is tracked in [0078](../../.backlog/items/0078-task-native-structured-compile.md).

## Consequences

- The glossary defines **Stages**, **Condensed rule**, and **Slot** in terms of this model.
- Numeric ML feature ids in the index YAML are out of scope.
- `parse` and `compile` do not import each other; the `compile_rules` script uses both.

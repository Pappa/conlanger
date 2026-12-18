# Structured rules overview

**Replacement implementation (in development).** Side-by-side with the legacy Index Diachronica parse ([index-diachronica-parser.md](./index-diachronica-parser.md)); see [ADR-0019](../adr/0019-structured-rules-typed-stages.md).

## Purpose

Greenfield package **`conlanger.structured`** holds typed **`stages`** (segment objects, not opaque strings) for **`index_diachronica_structured.yml`**. Phase 1 compile uses **Option A**: render to legacy-shaped strings, then the existing applier compile path ([structured-rules-compile.md](./structured-rules-compile.md)).

## Status

| Piece | State |
| --- | --- |
| Pydantic models + compact YAML I/O | implemented ([0063](../../.backlog/items/0063-task-structured-package-scaffold.md)) |
| HTML parse, render, compile, parity scripts | implemented (0064–0071); 0059 gates pass |
| Consumers (notebooks, fixture sampler) | on structured YAML ([0072](../../.backlog/items/0072-task-structured-consumer-updates.md)) |
| Shared-code decoupling, cutover | planned (0073–0074) |

## Consumers and migration

Code that wants the legacy document shape (string `stages`, `env` / `exception` strings) reads the structured YAML through **`load_legacy_document(path)`** in [`structured/legacy_document.py`](../../src/conlanger/structured/legacy_document.py). It loads `index_diachronica_structured.yml`, then renders each rule with the shared `config/` feature mappings. `compile_structured_rules` uses the same loader.

| Consumer | Before | Now |
| --- | --- | --- |
| [`sample_asca_guess_fixtures`](../../src/conlanger/scripts/sample_asca_guess_fixtures.py) | `--html`; parsed with `IndexDiachronicaParser` | `--yaml-in` (default `data/diachronica/index_diachronica_structured.yml`); the seed note records `yaml=` instead of `html=`; `position` / `dialect` contexts appear as JSON in the descriptive `env` / `exception` columns and are left out of the ASCA guess |
| [`05_01_apply_sound_changes.ipynb`](../../notebooks/05_01_apply_sound_changes.ipynb) | read a missing `./data/index_diachronica*.yml` with `yaml.load` and stopped with `RuntimeError` | `load_legacy_document(RULES_YAML)` on the structured YAML; creates its output folders; skips rules with empty `stages` (surface-unparsed, for example `French-∅_3`) |
| [`07_01_explore_sound_change_rule_data.ipynb`](../../notebooks/07_01_explore_sound_change_rule_data.ipynb) | `uv run compile_rules` (legacy YAML) | `uv run compile_structured_rules --yaml-in ../data/diachronica/index_diachronica_structured.yml`; the compiled `asca_rules.yml` has the same shape |

To refresh the inputs, run `uv run create_structured_index` and then `uv run compile_structured_rules`. None of these consumers reads or writes `data/diachronica/index_diachronica.yml`. At cutover ([0074](../../.backlog/items/0074-task-structured-sot-cutover-and-delete-legacy-parse.md)) the structured file takes the legacy name, so only the default paths change.

## Related

- [Structured rules schema](./structured-rules-schema.md)
- [Structured rules parse](./structured-rules-parse.md)
- [Structured rules compile](./structured-rules-compile.md)
- Plan [0003](../../.backlog/items/0003-plan-cleaned-rule-index.md)
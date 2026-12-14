# System map

End-to-end view of the Conlanger pipeline: what each stage does, where it lives today, and what it should produce. Product arc is locked in [ADR-0007](./adr/0007-generative-conlang-pipeline.md).

Most stages still live in **Jupyter notebooks** for exploration and convenience. The target shape is an **automated pipeline** in the `conlanger` package that runs all steps and emits constructed-language artifacts (grammar document, audio, evolved lexicon, and related outputs).

## Pipeline stages

Sound-change rule index processing — parse → compile → validate:

| Stage | Doc | Operator command |
| --- | --- | --- |
| Index Diachronica parse | [index-diachronica-parser.md](./system/index-diachronica-parser.md) | `uv run create_index` |
| Applier compile | [sound-change-applier.md](./system/sound-change-applier.md) · [compile-rules.md](./system/compile-rules.md) | `uv run compile_rules` → `diagnostics/compile/asca_rules.yml` |
| Validate | [validate.md](./system/validate.md) | `uv run validate_rules` (reads compiled YAML only) |

Corpus rules in YAML use an ordered **`stages`** list on each rule ([ADR-0011](./adr/0011-index-rule-stages.md)), not legacy `input`/`output` keys. Compile-time `input`/`output` exist only on the applier compile model after **stages** expansion.

A parallel **structured** rule index (`index_diachronica_structured.yml`, package `conlanger.structured`) is in development — typed segments, compact YAML, same parse → compile → validate seam via legacy-string render ([ADR-0019](./adr/0019-structured-rules-typed-stages.md)).

## Pipeline stages (legacy)

| Stage | Current implementation | Target artifacts |
| --- | --- | --- |
| **Data preparation** | [01_01_prepare_phoible_data.ipynb](../notebooks/01_01_prepare_phoible_data.ipynb), [01_02_prepare_wals_data.ipynb](../notebooks/01_02_prepare_wals_data.ipynb) | `notebooks/data/language_phonemes.npz`, `notebooks/data/language_parameters.npz`; later, automated ingest (see ticket) |
| **Phoneme inventory generation** | [02_01_phoneme_gan.ipynb](../notebooks/02_01_phoneme_gan.ipynb); [WGANGP](../src/conlanger/models/WGANGP.py) | GAN-generated inventories; ~100 bundled **preset inventories** in the package [ADR-0008](./adr/0008-gan-inventories-and-bundled-presets.md) |
| **Morphology / grammar parameters** | [02_02_wals_parameters_gan.ipynb](../notebooks/02_02_wals_parameters_gan.ipynb) | Generated WALS-like parameter sets for grammar/morphology modelling |
| **Lexicon generation** | [03_01_word_list.ipynb](../notebooks/03_01_word_list.ipynb), [03_02_generate_lexicon.ipynb](../notebooks/03_02_generate_lexicon.ipynb); [Lexicon](../src/conlanger/tools/Lexicon.py), [SyllableStructure](../src/conlanger/tools/SyllableStructure.py) | Proto-language root lexicon from inventory + phonotactics ([ADR-0009](./adr/0009-lexicon-generate-then-evolve.md)) |
| **Rule index (Index Diachronica)** | Parse: [`ingest/`](../src/conlanger/ingest/) (`IndexDiachronicaParser` in [`ingest/parser.py`](../src/conlanger/ingest/parser.py)); compile: [`compile/`](../src/conlanger/compile/) (`DiachronicSeries` in [`compile/models/rules.py`](../src/conlanger/compile/models/rules.py)); scripts: `uv run create_index`, `uv run compile_rules`, `uv run validate_rules`; planning on [plan 0003](../../.backlog/items/0003-plan-cleaned-rule-index.md) | Applier-neutral **rule index** YAML → `diagnostics/compile/asca_rules.yml` ([schema](./system/asca-rules-yaml-schema.md)); see [Pipeline stages](#pipeline-stages), [ADRs 0001–0006](./adr/), [0010](./adr/0010-historical-fidelity-class-first-status.md) |
| **Sound-change evolution** | [05_01_apply_sound_changes.ipynb](../notebooks/05_01_apply_sound_changes.ipynb) (partial); applier integration in package | Ordered **sound-change sequences** applied to lexicon (and related language state) across historical steps |
| **Generative rule sequences** | Not started | Model-proposed sound-change sequences from the rule index ([Future Work in CONLANGER.md](./CONLANGER.md#future-work), ticket) |
| **Outputs** | Not started | Translations at chosen historical periods; formal grammar document (HTML/PDF); sample audio (WAV) |

## Related docs

- [CONLANGER.md](./CONLANGER.md) — narrative background and notebook walkthrough
- [GLOSSARY.md](../GLOSSARY.md) — domain vocabulary
- [CONTEXT.md](../CONTEXT.md) — project overview and doc map
- [docs/adr/](./adr/) — architectural decisions

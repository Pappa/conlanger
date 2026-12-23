Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Point notebooks and `sample_asca_guess_fixtures` at structured SoT or documented dual path.

## Problem Statement

Three consumers still assume legacy YAML / `IndexDiachronicaParser` ([0058](../spikes/0058-structured-rules-migration.md) Q7 step 11).

## Description

Update `notebooks/05_01_apply_sound_changes.ipynb`, `07_01_explore_sound_change_rule_data.ipynb`, and `sample_asca_guess_fixtures.py` to load `index_diachronica_structured.yml` (or parametric path) and structured compile/validate commands. Document migration in `structured-rules-overview.md`.

## Acceptance Criteria

1. Scripts/notebooks run against structured artifacts without editing legacy `data/diachronica/index_diachronica.yml`.
2. Any test harness covering `sample_asca_guess_fixtures` passes under `uv run check`.
3. `uv run check` passes.

## Resolution

- New `conlanger.structured.legacy_document.load_legacy_document(path)` loads structured YAML and renders it to the legacy document shape. `compile_structured_rules`, the sampler and notebook 05_01 use it.
- `sample_asca_guess_fixtures`: `--html` (legacy parser) replaced by `--yaml-in` (default `index_diachronica_structured.yml`). Same rule order as legacy, so seed 20260802 picks the same 500 sources as the checked-in fixture. Two pre-existing bugs fixed: mapping-shaped `env` / `exception` crashed `guess_field`, and `build_sound_change_rule` passed `input` / `output` keys that `DiachronicSeries` no longer reads, so every guess validated `False`. Full-corpus run: 500 rows, 471 pass ASCA 0.10.3 validation. The checked-in fixture (`html=`, 370 ok under 0.10.2) was not regenerated.
- New tests: `tests/conlanger/scripts/test_sample_asca_guess_fixtures.py` (one real-ASCA test, skipped without `lib/bin/asca`) and `tests/conlanger/structured/test_legacy_document.py`.
- Notebook 07_01 calls `compile_structured_rules --yaml-in` (about 15 s, under its 60 s timeout). Notebook 05_01 uses the documented dual path: rendered legacy dict → `DiachronicSeries` → `run_asca`. Its `RuntimeError` guard is removed, it creates its output folders, and it skips rules with empty `stages`. No notebook runner is installed, so both were smoke-run by executing their cell sources (05_01 with ASCA mocked).
- Migration documented in `docs/system/structured-rules-overview.md` § Consumers and migration.

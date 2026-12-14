Type: task
Status: ready
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Point notebooks and `sample_asca_guess_fixtures` at structured SoT or documented dual path.
Blocked by: 0071

## Problem Statement

Three consumers still assume legacy YAML / `IndexDiachronicaParser` ([0058](../spikes/0058-structured-rules-migration.md) Q7 step 11).

## Description

Update `notebooks/05_01_apply_sound_changes.ipynb`, `07_01_explore_sound_change_rule_data.ipynb`, and `sample_asca_guess_fixtures.py` to load `index_diachronica_structured.yml` (or parametric path) and structured compile/validate commands. Document migration in `structured-rules-overview.md`.

## Acceptance Criteria

1. Scripts/notebooks run against structured artifacts without editing legacy `data/diachronica/index_diachronica.yml`.
2. Any test harness covering `sample_asca_guess_fixtures` passes under `uv run check`.
3. `uv run check` passes.
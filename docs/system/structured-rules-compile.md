# Structured rules compile (phase 1)

**Replacement implementation (in development).** Phase 1 uses **Option A** only ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)): **`structured.render.legacy_strings`** produces legacy-shaped `stages` / `env` / `exception`, then existing `compile_rules` logic runs unchanged.

## Script

```bash
uv run compile_structured_rules
```

Reads `data/diachronica/index_diachronica_structured.yml` by default, writes `diagnostics/structured/compile/asca_rules.yml` (same v4 schema as [asca-rules-yaml-schema.md](./asca-rules-yaml-schema.md)).

Flags mirror `compile_rules` where applicable: `--yaml-in`, `--compiled-out`, `--compiler-config`, `--sample-sporadic`, `--sample-dialect`, `--sample-alternatives`, `--seed`, `--limit`.

With no `--compiler-config`, this script loads `config/compile/asca/compiler_config.yml` (validate profile: `seed: 0`, `sample_*: false`). That fans out optional outputs and composed chains into v4 `alternatives` and `steps`, and applies series mappings. `compile_rules` still uses Pydantic defaults when the flag is omitted. Pass `--sample-alternatives` to override the file.

## Validation defaults

Point validate at structured outputs so the legacy inventory changelog is not appended:

```bash
uv run validate_rules \
  --compiled-in diagnostics/structured/compile/asca_rules.yml \
  --inventory-dir diagnostics/structured/inventory/
```

The compiled file from the default script already uses the validate profile, so inventory `step_idx` / `alt_idx` follow the same fan-out as `diagnostics/compile/asca_rules.yml`.

## Import seam

Scripts may import both `conlanger.structured` and `conlanger.compile`; packages stay isolated via import-linter ([pyproject.toml](../../pyproject.toml)).
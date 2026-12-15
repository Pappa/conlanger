# Structured rules compile (phase 1)

**Replacement implementation (in development).** Phase 1 uses **Option A** only ([0059](../../.backlog/items/0059-decision-structured-rules-phase1-gates.md)): **`structured.render.legacy_strings`** produces legacy-shaped `stages` / `env` / `exception`, then existing `compile_rules` logic runs unchanged.

## Script

```bash
uv run compile_structured_rules
```

Reads `data/diachronica/index_diachronica_structured.yml` by default, writes `diagnostics/structured/compile/asca_rules.yml` (same v4 schema as [asca-rules-yaml-schema.md](./asca-rules-yaml-schema.md)).

Flags mirror `compile_rules` where applicable: `--yaml-in`, `--compiled-out`, `--compiler-config`, `--sample-sporadic`, `--sample-dialect`, `--sample-alternatives`, `--seed`, `--limit`.

## Validation defaults

Point validate at structured outputs so the legacy inventory changelog is not appended:

```bash
uv run validate_rules \
  --compiled-in diagnostics/structured/compile/asca_rules.yml \
  --inventory-dir diagnostics/structured/inventory/
```

Use the **validate profile** from `config/compile/asca/compiler_config.yml` (`seed: 0`, `sample_*: false`) when comparing parity.

## Import seam

Scripts may import both `conlanger.structured` and `conlanger.compile`; packages stay isolated via import-linter ([pyproject.toml](../../pyproject.toml)).
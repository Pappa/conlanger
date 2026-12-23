Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Promote structured YAML to SoT and remove the legacy `conlanger.ingest` parser stack.
Blocked by: 0072, 0073, 0076

## Problem Statement

0057 requires deleting the string-based parser after parity; until cutover, two SoTs drift ([0057](0057-decision-structured-rules-side-by-side.md)).

## Description

After **0071** gates (or ledger): rename `index_diachronica_structured.yml` → `index_diachronica.yml` (and structured diagnostics paths to primary `diagnostics/` per owner-approved migration plan). Remove legacy parser code under `src/conlanger/ingest/` (parse passes, `IndexRule` string model), related tests, and `create_index` entrypoint if superseded. Update `pipeline_defaults.py`, ADR-0011 / glossary **Stages** for typed SoT, fold structured docs labels to primary. Keep Option A compile until a future Option C decision.

## Acceptance Criteria

1. Single committed SoT YAML with typed rules only; `uv run check` passes.
2. Parity gates re-run post-rename; inventory baselines updated only with documented owner approval.
3. `create_structured_index` (or renamed canonical command) is the documented ingest path in `docs/SYSTEM.md`.
4. Plan **0003** **Tasks** / **Not yet specified** updated; epic completion reviewed with owner.

## Out of Scope

- Deleting `conlanger.compile` or implementing Option C native compile.

## Resolution

- **SoT:** `data/diachronica/index_diachronica.yml` now holds the typed rules. It is byte-identical to the former `index_diachronica_structured.yml`.
- **Commands:** `create_index` (typed parse) and `compile_rules` (typed YAML, Option A render) are canonical. `create_structured_index`, `compile_structured_rules`, and `compare_structured_parity` are removed. `compile_rules` keeps its own defaults, so pass `--compiler-config config/compile/asca/compiler_config.yml` for the validate profile.
- **Parity gates after the rename** (legacy baseline from commit `2839d754`): identity 100%; inventory success 99.99%, error 99.46%, skipped 100%; compiled 99.93% (8608 of 8614). No uncovered rules.
- **Inventory baselines:** every rule that differs from the legacy baseline is one of the six entries approved in `diagnostics/parity-deviation-ledger.yml` (moved from `diagnostics/structured/`). Only Portuguese-e changes `ok` (FAILED → OK). The field-isolation CSVs also pick up the 0076 changes to French-∅_3 and Basque-*L, which had not been regenerated.
- **Deleted:** `conlanger.ingest`, `IndexRule`, the parity package, and shared helpers only the legacy parser used. The side-by-side changelog is kept as `diagnostics/inventory/analysis/0074-structured-inventory-changelog.csv`.
- **Behaviour change:** a line the grammar cannot parse, including one with no `→`, gets empty `stages` and a row in `diagnostics/parse/unparsed_rules.csv`. One corpus rule is affected (Guānhuà-yʔ_2); it does not appear in the compiled rules or inventory, before or after.
- **Docs:** ADR-0011, 0016, 0017, 0019, the glossary, and the system docs describe the typed SoT. The structured overview, parse, and compile pages are folded into `index-diachronica-parser.md` and `compile-rules.md`.
- AC4: plan 0003 needs no edit, because the structured items moved to epic 0077. Epic completion was reviewed with the owner on 2026-12-23: 0077 stays open for now.

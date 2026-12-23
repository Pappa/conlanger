Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: HTML source, overlays, skip policy, and `compare_structured_parity` identity gate at 100%.
Blocked by: 0064

## Problem Statement

Structured output must match legacy provenance (`raw`, `source`) and section wiring before rule grammar work; otherwise parity reports are unusable ([0058](../spikes/0058-structured-rules-migration.md) Q4).

## Description

Implement `structured/parse/html_source.py`, `overlays.py`, `section_policy.py`: lxml walk of `data/diachronica/index_diachronica.html`, apply `manual_mappings`, `index_corrections`, `skip_rules` / `skip_sections`, series/section policy from config — **without** string `stages` parsing yet (rules may be placeholders or omitted until **0066**). Add script `compare_structured_parity` with **identity gate**: for every legacy rule, `rule_id`, section `index`/`section`, `raw`, `source`, and `status` equal between legacy YAML oracle and structured build output. Write `diagnostics/structured/parse/` diagnostics layout per 0058 Q3.

## Acceptance Criteria

1. Identity gate reports **100%** match on the fields above for all 9,201 rules when compared to committed `data/diachronica/index_diachronica.yml`.
2. `compare_structured_parity` registered in `[project.scripts]`; help text documents identity vs later inventory gates.
3. `uv run check` passes.

## Out of Scope

- Tier grammar and `create_structured_index` full output (**0066**).
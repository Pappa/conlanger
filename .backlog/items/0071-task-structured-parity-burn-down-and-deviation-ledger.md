Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Meet 0059 cutover gates or record approved waivers in a deviation ledger.

## Problem Statement

Cutover requires measurable gates ([0059](0059-decision-structured-rules-phase1-gates.md), ADR-0019): inventory CSV row agreement and per-rule `asca_rules.yml` byte identity, with owner-approved ledger for gaps.

## Description

Run full pipeline: `create_structured_index` → `compile_structured_rules` → `validate_rules` (structured paths). Extend `compare_structured_parity` to compute: (1) percent matching rows in each of `rule-inventory-success.csv`, `rule-inventory-error.csv`, `rule-inventory-skipped.csv`; (2) percent of rules with byte-identical compiled entries in validate profile. Burn down regressions. Add checked-in **deviation ledger** (e.g. `diagnostics/structured/parity-deviation-ledger.md` or YAML) listing every intentional diff with `rule_id` and reason; owner approval noted in ledger header or PR.

## Acceptance Criteria

1. Gates: **≥95%** on each of the three inventory CSV comparisons **and** **≥95%** per-rule `asca_rules.yml` byte identity, **or** every sub-threshold rule appears in the ledger with documented owner approval.
2. `compare_structured_parity` prints gate pass/fail in CI-friendly form.
3. `uv run check` passes.
4. Plan **Not yet specified** updated to remove “structured stack implementation (Q7 step 2+)” item when gates pass.

## Notes

- Do not waive failures silently; 0059 forbids silent waive.

## Resolution

- All 0059 gates pass with an empty ledger (`compare_structured_parity --gate all` exits 0): identity 100%; inventory success 99.99%, error 97.88%, skipped 100.00%; compiled byte identity 99.64% (8583 of 8614).
- Burn-down: re-ran structured validate (stale inventory); stress now renders before the subscript (`V:[+stress]₂`); legacy prose heuristics ported into `structured/parse/prose.py` (`maybe`, `odd syllables`, bare `∅` env, dialect-name exception tail, `, short only)` tail); `validate_rules` accepts a relative `--compiled-in`.
- Residual diffs (Basque-*L, Portuguese-e, 31 compiled rules) move to [0076](0076-task-structured-parity-residual-diffs.md): fix or ledger with owner approval before cutover.
- AC4 not applicable: plan 0003 **Not yet specified** never contained a "structured stack implementation (Q7 step 2+)" item.

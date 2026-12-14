Type: task
Status: ready
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Meet 0059 cutover gates or record approved waivers in a deviation ledger.
Blocked by: 0070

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
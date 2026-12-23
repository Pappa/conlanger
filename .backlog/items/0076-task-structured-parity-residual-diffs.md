Type: task
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Fix or ledger the residual legacy-vs-structured diffs left after the 0071 parity gates passed.

## Problem Statement

Task [0071](0071-task-structured-parity-burn-down-and-deviation-ledger.md) closed with every 0059 gate above 95%, but some rules still differ between the legacy and structured pipelines. Decision [0059](0059-decision-structured-rules-phase1-gates.md) forbids silent waivers. Each residual diff must be fixed in the structured stack or recorded in `diagnostics/structured/parity-deviation-ledger.yml` with a reason and owner approval before the cutover in [0074](0074-task-structured-sot-cutover-and-delete-legacy-parse.md).

Gate state at 0071 close (`uv run compare_structured_parity --gate all`):

- Inventory: success 99.99%, error 97.88%, skipped 100.00%.
- Compiled `asca_rules.yml` byte identity: 99.64% (8583 of 8614 rules; 31 differ).

## Description

For each rule below, compare the legacy and structured outputs in `diagnostics/compile/asca_rules.yml` and `diagnostics/structured/compile/asca_rules.yml`. Then do one of these:

- fix the structured parse or render so the output matches legacy; or
- decide that the structured output is the better one, and add a ledger entry with the `rule_id` and the reason.

### Inventory diffs

- **Basque-*L**: legacy splits the prose line into two failing alternatives (`alt_idx` 0 and 1). Structured emits one `format_error` row ("no compile steps from stages").
- **Portuguese-e**: legacy keeps a stray `”` in the env (`/ ”_$ɪ:[+long]#`) and fails. Structured drops it and succeeds. The structured output looks correct, so this is a ledger candidate.

### Compiled diffs, grouped by likely cause

1. **Environment dropped by structured.** Legacy keeps the env; structured emits no env.
   - Basque-a-o-e, Basque-a_3, Basque-o
   - Jarawa-∅, Motilón-i, Old-Low-Franconian-ai-u, Old-Provençal-ɡ_4, Vowel-Shifts_2-n̩
   - Old-Irish-oː_3, Old-Irish-—-e,o, Old-Irish-—-hn-hm, Old-Irish-—-l,hl-l,hr-lp,s,n-rp,s-ln, Old-Irish-—-s, Old-Irish-—-st-zd (legacy env holds `[]`)
   - AritinÅitiÉ£-a-longC, Mbiywom-a-longC (structured loses the `#_` before `//`)
2. **Stress placement in the output.**
   - Cayuga-”VCCCaCV, Onondaga-”VCCCaCV, Onondaga-”VːCCVː: legacy output has unbalanced parentheses; structured output does not.
   - French-V”e, Spanish-”je.o-”je.a, Romanian-”elːa: the stressed segment differs.
3. **Raw `”` left in env.** French-a_2, French-e, French-e_2: structured leaves `”` where legacy renders `:[+stress]`.
4. **Contradictory matrix merge.** Tuscarora-ə̃ː: structured emits `:[-long, +stress, +long, -stress]`; legacy emits `:[+long, -stress]`.
5. **Status or note only.**
   - Basque-*L, Eritai-iC, Old-Provençal-ɡ_3: no rule string on either side; the entries differ in other fields.
   - French-∅_3: legacy emits a broken rule (`{n,l,ɲ,z_r`); structured emits none.

## Acceptance Criteria

1. Every rule listed above is either byte-identical in compiled output (and matching in inventory) or has a ledger entry with its `rule_id` and a non-empty reason.
2. Each ledger entry carries its own owner approval (`owner_approved: true`, with `approval_note`) before 0074 starts.
3. `uv run compare_structured_parity --gate all` still passes.
4. `uv run check` passes.

## Notes

- Regenerate with `create_structured_index` → `compile_structured_rules` → `validate_rules --compiled-in diagnostics/structured/compile/asca_rules.yml --inventory-dir diagnostics/structured/inventory`.
- Where legacy output is itself broken (unbalanced parentheses, stray `”`), prefer the ledger over copying the defect.

## Approved deviations

Copied from `diagnostics/parity-deviation-ledger.yml` when [0079](0079-task-structured-package-refactoring.md) deleted that file.

```yaml
entries:
- rule_id: Portuguese-e
  reason: >-
    Legacy keeps a stray `”` in the env (`/ ”_$ɪ:[+long]#`) and fails ASCA
    validation. Structured drops it and succeeds.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
- rule_id: Cayuga-”VCCCaCV
  reason: >-
    Legacy output has unbalanced parentheses (`{V:[+stress]((C)CaCV,...}`).
    Structured puts the stress on the optional C and balances them.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
- rule_id: Onondaga-”VCCCaCV
  reason: >-
    Legacy output has unbalanced parentheses (`{V:[+stress]((C)CaCV,...}`).
    Structured puts the stress on the optional C and balances them.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
- rule_id: Onondaga-”VːCCVː
  reason: >-
    Legacy output has unbalanced parentheses (`(C):[+stress]((C)CV:[-long]`).
    Structured emits `(C)(C:[+stress])CV:[-long]`.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
- rule_id: French-V”e
  reason: >-
    Index `→ ”Vi` marks V as stressed. Structured renders `V:[+stress]i`;
    legacy renders `Vi:[+stress]`, which moves the stress onto the i.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
- rule_id: Spanish-”je.o-”je.a
  reason: >-
    Index `”jo` marks the syllable stressed. Structured renders `jo:[+stress]`
    (the vowel). Legacy renders `j:[+stress]o` (the glide) only because `}` is
    not a boundary in its stress regex.
  owner_approved: true
  approval_note: Approved by the owner on 2026-12-23 (0076).
```

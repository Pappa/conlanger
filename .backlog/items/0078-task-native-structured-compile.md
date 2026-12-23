Type: task
Status: needs-triage
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Option C: compile typed rules straight to ASCA, without rendering them to strings first.

> **Maintainer note (2026-12-23):** The maintainer is currently undecided about whether this should be implemented. Do not start work until they decide.

## Problem Statement

The rule index stores typed rules, but compile works on strings. Under **Option A** ([ADR-0019](../../docs/adr/0019-structured-rules-typed-stages.md)), `load_legacy_document` renders each typed rule to Index-shaped strings. About 25 ordered text passes in `conlanger.compile` then work out the structure again. The result depends on pass order and bracket scanning, and the renderer exists only to feed those passes.

Option A works: the last full validation had 9,237 OK, 184 failed, and 62 skipped rows. The expected gain is easier maintenance, not many more valid rules.

## Description

If approved, build **Option C** from spike [0058](../spikes/0058-structured-rules-migration.md) Q5:

- Render each typed segment to ASCA text, using the existing config in `config/compile/asca/`.
- Handle steps that need several fields on the typed objects: chain expansion, parallel nulls, optional outputs, subscript references, identity exceptions, syllable position, and group mappings.
- Move validation code that imports the current compiler to a neutral module.
- Remove the string renderer and the string passes it feeds.

The index YAML, the v4 `asca_rules.yml` shape, and the validate step stay the same.

Spike 0058 estimated 1,500–2,500 new lines plus tests. That estimate predates the typed parser, so treat it as rough.

## Decision needed

Should Option C be implemented? Reasons to go ahead would be:

- repeated bugs caused by the text passes
- a second sound-change applier, such as Brassica
- a compile feature that strings cannot express cleanly

If yes, start with a small spike: compile only the simple rules natively, send the rest through the current path, and compare the output with the committed `asca_rules.yml`. Use the result to re-estimate the work and split this ticket. If no, rename the string renderer's `legacy` and `Tier1` names (0079–0081 leave them unchanged), then set this ticket to `wontfix`.

## Acceptance Criteria

Provisional, to be confirmed at triage:

1. `compile_rules` compiles typed rules without rendering them to Index-shaped strings.
2. In the validate profile, every compiled rule matches the `asca_rules.yml` committed just before the change or has an owner-approved entry in a deviation ledger.
3. No rule changes from OK to FAILED in the inventory without owner approval.
4. The string renderer and unused string passes are deleted.
5. ADR-0019 and `docs/system/compile-rules.md` describe the new compile path.
6. `uv run check` passes.

## Out of scope

- Changes to parsing or the typed index schema.
- Adding a second applier.

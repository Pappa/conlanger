Type: task
Status: resolved
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Split feature mapping config into parse-time Index normalization and compile-time ASCA targets; wire loaders and call sites.
Blocked by:

## Problem Statement

Legacy ingest applies all of `config/parser/feature_mappings.yml` at **parse**, baking ASCA feature names into the YAML index. The structured-rules track needs **Index names in the SoT** and ASCA renames at **compile**. The monolithic file must become two configs with clear ownership.

## Description

The owner splits the existing mapping file into:

- `config/parser/feature_mappings.yml` — mappings applied at **parse** (Index synonym / cleaned-index names only).
- `config/compile/asca/feature_mappings.yml` — mappings applied at **compile** (ASCA targets, bundles, tone rows, polarity inverts).

Implement wiring so legacy parse, legacy compile, and future structured compile each read the correct file. No behavior change on committed `index_diachronica.yml` / inventory baselines until the split is validated; document any intentional baseline shift.

**Hard dependency:** no greenfield **structured** parser or `conlanger.structured` implementation may start until this task is **resolved**.

## Acceptance Criteria

1. Both YAML files exist; parser loader reads only the parser file; compiler loader reads only the compile file (paths as above).
2. `apply_feature_mappings` (or successors) runs at parse with parser mappings only; compile applies compile mappings when building ASCA strings.
3. Existing tests pass; add or update tests that prove compile-time mappings are not applied during parse (and vice versa) for a minimal fixture.
4. `docs/system/index-diachronica-parser.md` (and compile docs if needed) describe the two-tier policy; remove stale “single file at parse” wording.
5. `uv run check` passes on a clean tree.

## Notes

- Owner will perform the physical YAML split before or in parallel with implementation.
- Decision [0059](0059-decision-structured-rules-phase1-gates.md) row 4 records this split as the chosen policy.

## Out of Scope

- Implementing the structured-rules package itself.
- Numeric ML feature ids on YAML (see plan **0005**).

## Comments

- Opened 2026-12-14 from decision **0059** owner resolution (Q4).
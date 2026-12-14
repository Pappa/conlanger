Type: task
Status: wontfix
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Represent Index length `ː` as distinctive feature `+long` (and optional `(ː)`) before the structured parser rewrite.
Blocked by:

## Problem Statement

Length is currently carried as IPA `ː` in **stages** strings and structured segments (`modifiers`). That complicates byte parity on `asca_rules.yml` and applier-neutral feature geometry. Decision **0059** treats `+long` as the canonical representation before greenfield parse.

## Description

Migrate the legacy index path (parse, YAML SoT, legacy-string renderer inputs) so length is modeled with Index distinctive feature **`long`** (`+long` / `[-long]`) instead of bare `ː` in segment spellings where the project policy applies, including optional length `(ː)` cases. Update compile mappings in `config/compile/asca/feature_mappings.yml` (after **0060**) so ASCA compile still emits correct rules. Refresh baselines (`index_diachronica.yml`, inventory, `asca_rules.yml`) with documented deltas.

**Hard dependency:** resolve before any `conlanger.structured` parser implementation (same gate as **0060**).

## Acceptance Criteria

1. Corpus rules that today use `ː` / `(ː)` in **stages** (or equivalent parse output) use `+long` / optional `long` feature notation in the applier-neutral YAML per an documented migration rule (golden fixtures cover optional length and env-only length).
2. Legacy parse → compile → validate still runs; committed inventory **ok** rates do not regress versus pre-migration baseline beyond owner-approved deviation ledger entries.
3. Structured-rules spike examples and forthcoming schema docs describe length via **`modifiers`** or **`features`**, consistent with this migration (no duplicate `ː` + `+long` on the same segment).
4. `uv run check` passes.

## Notes

- May require owner-approved inventory baseline refresh when `asca_rules.yml` byte shape changes for length rules.
- Parity gate **0059** allows documented exceptions; this task reduces those for length.

## Out of Scope

- Implementing `conlanger.structured` itself.
- Deleting legacy compile.

## Comments

- Opened 2026-12-14 from decision **0059** (Q2b): before structured parser rewrite.
- **Reopened 2026-12-14** after reverting failed implementation **`e8e506d1`** (revert **`6c5ff79f`**). Owner feedback: mapping optional length `(ː)` → `(+long)` in applier-neutral YAML is not acceptable neutral rule syntax (the attempt also treated this like a feature modifier rather than length). Revisit strategy before structured parse — options under consideration: expand optional length to explicit alternation sets `{segment, segment[+long]}` at parse (may conflict with nested-set policy), or omit optional length markers from cleaned YAML if they do not affect rule application (needs verification). The reverted commit regressed validate inventory sharply (hundreds of new errors vs pre-migration baseline); acceptance criterion on inventory OK rate was not met.
- **`wontfix` 2026-12-14:** No legacy-path migration of `ː` → `+long`; keep opaque **stages** as today. ASCA underspecifies length on match (bare `a` / `V` matches long lexicon tokens). Structured parser may still use **`modifiers`** / **`features`** for length without this task. Not a prerequisite for **`conlanger.structured`** (see ADR-0019 amendment).
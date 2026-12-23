Type: spike
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Size greenfield structured rules: construct inventory, schema, isolation map, parity plan.
Result: [0058-structured-rules-migration.md](../spikes/0058-structured-rules-migration.md)
Blocked by:

## Question

1. What is a **complete inventory** of rule and segment constructs in Index Diachronica (frequency and examples), beyond the minimum list in decision **[0057](0057-decision-structured-rules-side-by-side.md)**?
2. What **pydantic schema sketch** for **`StructuredRule`**, **`stages`**, **`env`**, **`exception`**, and segment types covers that inventory without ASCA-specific fields?
3. What **new package layout**, scripts, YAML path, and **isolated docs** files are required for the side-by-side stack?
4. Which **existing inputs and config files** are reused (HTML path, every `config/parser/*` and `config/compile/*` file the legacy loader reads), with **zero** reuse of ingest/compile Python modules?
5. What must change in **compile**, **validate**, and **inventory** for structured YAML, and what is a realistic path to **≥ 95%** validate `ok` parity vs legacy?
6. How hard is **byte-identical** compiled ASCA output vs parity **A** in **[0057](0057-decision-structured-rules-side-by-side.md)**?
7. What **ordered migration checklist** ends with deleting the legacy parser and renaming structured YAML to primary SoT?

## Comments

- Findings file uses **TLDR** at top; link from this item when **`Status: resolved`**.
- Do not implement production code in the spike; prototypes in spike branch or notes only.
- Resolved 2026-12-13: findings in [0058-structured-rules-migration.md](../spikes/0058-structured-rules-migration.md) (go, staged plan; open questions listed there).
- Open questions → decision [0059](0059-decision-structured-rules-phase1-gates.md); ADR 0019 after 0059 is resolved.

# Prefer SoT fidelity with class-first transforms; hold out meaning-changing cases

When cleaning Index Diachronica rules toward ASCA-valid **index rules**, prefer **historical fidelity** and **class-first** safe transforms; hold out meaning-changing cases. Domain terms in [GLOSSARY.md](../../GLOSSARY.md); this ADR records the trade-off.

## Considered Options

- **Class-first fidelity ladder + skip instead of inaccurate rewrite (chosen)** — scales mechanical fixes; keeps provenance honest; defers hard cases with filterable reasons (e.g. `valid-but-inaccurate`).
- **Allow valid-but-inaccurate substitutes when ASCA cannot express the claim** — maximises “compiles” metrics early; silently drifts from Index Diachronica.
- **Case-by-case human edit of every failure** — highest care per rule; does not scale to thousands of inventory failures.
- **Persist full state (`status`/`reason`/`description`) on every YAML rule** — convenient without the CSV; couples the applier-neutral index to validator diagnostics and bloats the SoT.

## Consequences

- The index carries only a thin optional `status` (`skipped`; omitted means active), with no reason string.
- **`status: skipped` is config-only.** An **index rule** is skipped only when its **rule id** is in `parser_config.yml` `skip_rules`; a **sound-change section** only when its `index` is in `skip_sections`. Parse must not auto-skip missing-arrow, gloss-only, or otherwise unrepresentable lines: they stay in parse → compile → validate so ASCA can fail in the open. Boolean `skipped: true` / `skip: true` are not index fields. See [GLOSSARY.md](../../GLOSSARY.md) (**Status**, **Skipped**) and [ADR-0013](0013-parse-compile-validate.md).
- Validation reports are analysis artifacts (e.g. pandas), not long-term SoT.
- Correction workflow, abbreviation, and feature-normalisation work follow this ladder and authority split.

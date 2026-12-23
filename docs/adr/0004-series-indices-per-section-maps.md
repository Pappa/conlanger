# Keep Index Diachronica series indices; map them at compile

Subscript digits and letters on segments in Index Diachronica (e.g. `x₂`) are **correspondence-series indices**, not decorative typography. They are unusable in applier parsers as-is. The rule index keeps them literal; **series mappings** (index → segment) resolve them at compile, scoped hierarchically by section, in `config/compile/asca/compiler_config.yml`. They are never silently stripped to the base letter.

- **Collective subscripts** fan out to member indices at parse (**series expansion**, global, in `parser_config.yml` `series_expansions`), giving flat member lists in index fields with `raw` unchanged.
- When no map exists for an index, it stays literal and **compile validation** reports the failure (e.g. `unknown_character` for `₁`).
- Unmapped indices do not get `status: skipped`. Skipping is for triage after correction ([ADR-0010](0010-historical-fidelity-class-first-status.md)).

## Considered Options

- **Retain indices + per-section maps at compile (chosen)**: preserves author intent in `raw` and in the index.
- **Strip subscripts at ingest**: simpler strings; wrong when the letter stands for a series member.
- **Expand indices at parse from a generated series table**: inferring rows from rule input and output conflates sound changes with notation definitions and can collapse multi-step rules to identity.

## Consequences

- Parse must not “fix” indices by deleting them, neither from `raw` nor as a silent fallback for unmapped tokens.
- Unmapped series should be reportable in the validation inventory, not silently guessed.
- Applier compilers consume ASCA-parseable strings from index fields; `raw` remains the Index audit surface.

## Out of scope

- **Positional slots** (`C₁`, `V₂`) and **identity subscripts** (`V₀`) need ASCA reference syntax, not correspondence-series tables.

## Glossary

See [GLOSSARY.md](../../GLOSSARY.md): **Subscript notation**, **Correspondence-series index**, **Correspondence series**, **Collective subscript**, **Positional slot**, **Identity subscript**.

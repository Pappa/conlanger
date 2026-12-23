# Parse working-line order and HTML-only `raw`

Per-rule parse applies overlays to a **working copy** of the extracted Index line. The stored **`raw`** field is always the HTML extract (Unicode subscripts, whitespace collapsed) and is **never** rewritten by corrections, manual mappings, section mappings, or later transforms.

**Working-line order** (after Phase A HTML text extraction):

1. **Index Diachronica correction** overlay by **rule id** (`config/parser/index_corrections.yml`) on the working copy only.
2. **Manual mapping** (`manual_mappings.yml`) — applied in **definition order**; substring or regex rewrite on the working copy.
3. **Section mapping** (`parser_config.yml` `section_mappings`, ancestry merge).
4. Quoted-prose short-circuit, then first-`;` comment partition, symbol normalisation, structural split, and class-first field transforms (detail in [index-diachronica-parser](../system/index-diachronica-parser.md)).

Structured **`IndexContext.position`** extraction runs **after** structural split, not on the whole working line.

## Considered Options

- **Corrections replace `raw`** — conflates maintainer overlay with HTML audit trail; inventory diffs could not see HTML vs corrected claim side by side in one field.
- **HTML-only `raw` + corrections on working line (chosen)** — `raw` matches published Index text; corrections still drive parsed `stages` / `env` / `exception`; `source` still points at the HTML `<p>`.

## Consequences

- Correction content ([ADR-0012](0012-index-diachronica-corrections-overlay.md)) applies to the **working line**, not to **`raw`**.
- The parser doc per-rule table and `parse_html_tree` (`parse/html_source.py`) must match this order: corrections → manual mappings → section mappings.
- When an overlay exists, `raw` shows the HTML line and the parsed fields follow the correction.

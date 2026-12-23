# Structured rule test fixtures

Small slices of Index Diachronica for fast unit tests (not the multi‑MB `data/diachronica/` files).

| File | Role |
|------|------|
| `render_golden_slice.html` | HTML with `<section id=…>` wrappers for golden rule ids |
| `render_golden_slice_legacy.yml` | Legacy oracle rows for those rules |
| `render_golden_slice_structured.yml` | Structured YAML for the same rules |
| `surface_parse_golden_rules.yml` | `rule_id` + `raw` only (surface-parse tests) |
| `compile_fanout_golden_structured.yml` | Chain, parallel, unequal slots, nested set, and alternatives rules for validate-profile compile goldens |

After changing the HTML slice, update `source` on each rule in `render_golden_slice_legacy.yml`
to match structured parse output (`render_golden_slice.html:<line>`), or the render golden tests fail.
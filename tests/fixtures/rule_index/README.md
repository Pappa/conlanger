# Rule index test fixtures

Small slices of Index Diachronica for fast unit tests (not the multi‑MB `data/diachronica/` files).

| File | Role |
|------|------|
| `render_golden_slice.html` | HTML with `<section id=…>` wrappers for golden rule ids |
| `render_golden_slice_legacy.yml` | Expected ``legacy_strings`` output for those rules |
| `render_golden_slice_index.yml` | Rule index YAML for the same rules |
| `surface_parse_golden_rules.yml` | `rule_id` + `raw` only (surface-parse tests) |
| `compile_fanout_golden_index.yml` | Chain, parallel, unequal slots, nested set, and alternatives rules for validate-profile compile goldens |

After changing the HTML slice, update `source` on each rule in `render_golden_slice_legacy.yml`
to match parse output (`render_golden_slice.html:<line>`), or the render golden tests fail.
Type: epic-duck:plan
Status: in-progress

## Destination

Replace the legacy string-**stages** index with a **structured rules** source of truth (**`StructuredRule`** YAML, no string **`stages`**) built by an isolated greenfield parser, proven against legacy by parity gates, then cut over and the legacy parser deleted.

Split out of the cleaned rule index epic [0003](0003-plan-cleaned-rule-index.md). Items 0060 (feature-mapping split, resolved) and 0061 (length mark, `wontfix`) intentionally stay on 0003.

## Notes

- **Agent entry:** [GLOSSARY.md](../../GLOSSARY.md), [docs/SYSTEM.md](../../docs/SYSTEM.md), [ADR-0019](../../docs/adr/0019-structured-rules-typed-stages.md), [index-diachronica-parser.md](../../docs/system/index-diachronica-parser.md).
- Sizing spike: [0058](../spikes/0058-structured-rules-migration.md) (verdict: go with staged plan).
- Phase 1 stops at Option A parity (legacy-string render + existing compile).
- After cutover, clean up in this order: [0079](0079-task-structured-package-refactoring.md) (remove code), [0080](0080-task-package-layout-and-names.md) (move and rename), [0081](0081-task-docs-and-adr-cleanup.md) (docs). [0083](0083-task-rename-string-renderer.md) renames the string renderer.

## Decisions so far

- [Structured rules side-by-side](0057-decision-structured-rules-side-by-side.md): greenfield **`StructuredRule`** model, `index_diachronica_structured.yml`, parity gate then delete legacy parser.
- [Structured rules phase-1 gates](0059-decision-structured-rules-phase1-gates.md): compact typed YAML, parity gates (inventory CSVs + per-rule `asca_rules.yml`), ADR 0019.
- [Structured rules implementation breakdown](0062-decision-structured-rules-implementation-breakdown.md): ticket map, sequencing, phase-1 design rationale (Option A compile).

## Not yet specified

_(none)_ — native structured compile (Option C) is tracked as [0078](0078-task-native-structured-compile.md) on epic [0003](0003-plan-cleaned-rule-index.md).

## Out of scope

- Feature-mapping split and length-mark work ([0060](0060-task-split-feature-mappings-parse-compile.md), [0061](0061-task-length-mark-plus-long-feature.md)); remain on [0003](0003-plan-cleaned-rule-index.md).

## Decisions

| Decision | Overview | Status |
|----------|----------|--------|
| [0057-decision-structured-rules-side-by-side.md](0057-decision-structured-rules-side-by-side.md) | Greenfield structured **StructuredRule** YAML; side-by-side parity then cutover. | resolved |
| [0059-decision-structured-rules-phase1-gates.md](0059-decision-structured-rules-phase1-gates.md) | Parity gates, schema/YAML policy, rare notations; unblocks ADR 0019 and implementation. | resolved |
| [0062-decision-structured-rules-implementation-breakdown.md](0062-decision-structured-rules-implementation-breakdown.md) | Ticket breakdown and sequencing for structured stack (0057 / 0058 / 0059). | resolved |

## Tasks

| Task | Overview | Status |
|------|----------|--------|
| [0063-task-structured-package-scaffold.md](0063-task-structured-package-scaffold.md) | `conlanger.structured` package, ADR-0019 models, import-linter, doc skeletons. | resolved |
| [0064-task-structured-config-loaders-and-validate-neutral-corrections.md](0064-task-structured-config-loaders-and-validate-neutral-corrections.md) | Structured config loaders; neutral corrections in `validate_rules`. | resolved |
| [0065-task-structured-html-overlays-and-identity-parity.md](0065-task-structured-html-overlays-and-identity-parity.md) | HTML, overlays, `compare_structured_parity` identity gate 100%. | resolved |
| [0066-task-structured-tier1-parse.md](0066-task-structured-tier1-parse.md) | Tier-1 lexer/grammar; `create_structured_index`. | resolved |
| [0067-task-structured-tier1-render-and-compile-script.md](0067-task-structured-tier1-render-and-compile-script.md) | Tier-1 legacy renderer; `compile_structured_rules`; validate smoke. | resolved |
| [0068-task-structured-tier2-parse-and-render.md](0068-task-structured-tier2-parse-and-render.md) | Tier-2 matrices, subscripts, stress, variation, nested sets, bindings. | resolved |
| [0069-task-structured-tier3-parse-and-render.md](0069-task-structured-tier3-parse-and-render.md) | Tier-3 prose, position, dialect, else, sporadic, gloss. | resolved |
| [0070-task-structured-chains-alternatives-and-render.md](0070-task-structured-chains-alternatives-and-render.md) | Chains, alternatives, parallel nulls, compile fan-out. | resolved |
| [0071-task-structured-parity-burn-down-and-deviation-ledger.md](0071-task-structured-parity-burn-down-and-deviation-ledger.md) | 0059 parity gates; deviation ledger. | resolved |
| [0072-task-structured-consumer-updates.md](0072-task-structured-consumer-updates.md) | Notebooks and `sample_asca_guess_fixtures` on structured path. | resolved |
| [0073-task-neutral-extract-compile-ingest-shared-code.md](0073-task-neutral-extract-compile-ingest-shared-code.md) | Neutral shared modules; end `compile`→`ingest` imports. | resolved |
| [0074-task-structured-sot-cutover-and-delete-legacy-parse.md](0074-task-structured-sot-cutover-and-delete-legacy-parse.md) | Promote structured SoT; delete legacy ingest parser. | resolved |
| [0075-task-docs-and-import-lint-hygiene.md](0075-task-docs-and-import-lint-hygiene.md) | Doc and lint drift from spike 0058 open question 8. | resolved |
| [0076-task-structured-parity-residual-diffs.md](0076-task-structured-parity-residual-diffs.md) | Fix or ledger residual legacy-vs-structured parity diffs before cutover. | resolved |
| [0079-task-structured-package-refactoring.md](0079-task-structured-package-refactoring.md) | Remove unused code, duplicate code, and old format readers; no output changes. | resolved |
| [0080-task-package-layout-and-names.md](0080-task-package-layout-and-names.md) | Lay packages out as parse, compile, and validate; drop "structured" from names; no output changes. | resolved |
| [0081-task-docs-and-adr-cleanup.md](0081-task-docs-and-adr-cleanup.md) | Make docs, ADRs, the glossary, and comments describe the current system. | resolved |
| [0083-task-rename-string-renderer.md](0083-task-rename-string-renderer.md) | Rename the string renderer's `legacy` names and delete `load_legacy_document`. | resolved |
| [0082-task-remove-asca-guess-fixtures-and-validate-asca.md](0082-task-remove-asca-guess-fixtures-and-validate-asca.md) | Delete the unused ASCA guess sampler and its data; make `validate_asca_body` the only whole-rule ASCA check. | resolved |

## Spikes

| Spike | Overview | Status |
|-------|----------|--------|
| [0058-spike-structured-rules-migration.md](0058-spike-structured-rules-migration.md) | Construct inventory, schema, isolation map, migration checklist for structured rules. | resolved |

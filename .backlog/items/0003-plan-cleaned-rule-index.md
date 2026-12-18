Type: epic-duck:plan
Status: in-progress

## Destination

A **cleaned rule index** (applier-neutral YAML source of truth) derived from **Index Diachronica HTML**, where **index rules** **compile** to valid ASCA — with **historical fidelity** and a scalable correction workflow.

A parallel track adds **structured rules** (**`StructuredRule`** JSON/YAML, no string **`stages`**) via an isolated greenfield parser; legacy string index remains until **≥ 95%** validate parity, then legacy parse is removed ([0057](0057-decision-structured-rules-side-by-side.md)).

## Notes

- **Agent entry:** [GLOSSARY.md](../../GLOSSARY.md), [docs/SYSTEM.md](../../docs/SYSTEM.md), ADRs under `docs/adr/` (especially parse → compile → validate).
- **Structured rules (side-by-side):** decision [0057](0057-decision-structured-rules-side-by-side.md); sizing spike [0058](0058-spike-structured-rules-migration.md) (**resolved** — [findings](../spikes/0058-structured-rules-migration.md), verdict go with staged plan). New docs only in dedicated files under `docs/`, labeled as replacement implementation until cutover.

## Decisions so far

- [Valid ASCA rule strings](0015-decision-valid-asca-rule-strings.md): `input > output [/env] [|exception]`; validate via ASCA parse pipeline.
- [YAML SoT shape](0016-decision-yaml-sot-shape.md): `abbreviations` + `sections`; uniform **`stages`** spine ([ADR-0011](../../docs/adr/0011-index-rule-stages.md)).
- [Historical fidelity vs validity](0017-decision-historical-fidelity-vs-validity.md): fidelity-first edits; cluster correction passes ([ADR-0010](../../docs/adr/0010-historical-fidelity-class-first-status.md)).
- [Abbreviations and class letters](0018-decision-abbreviations-and-class-letters.md): features at ingest; **`group_mappings`** at compile—not `.alias` `-l`.
- [Extract-only ingest](0019-decision-extract-only-ingest.md): applier-neutral YAML from HTML; parse-time surface norm bounds.
- [Validation inventory](0020-decision-validation-inventory.md): `create_index` + `validate_rules`; CSV splits and ok changelog.
- [Parse-time correction cluster](0021-decision-parse-time-correction-cluster.md): standing parse correction recipe before compile.
- [Series and section mappings](0022-decision-series-and-section-mappings.md): parse expansion; **`section_mappings`** / **`skip_sections`** config.
- [Optional outputs and nested sets](0023-decision-optional-outputs-nested-sets.md): alt idx, flatten nested sets, IO optional hold-outs.
- [Compile segment transforms](0024-decision-compile-segment-transforms.md): grouping, IPA, tone, clicks, etc. at compile.
- [Env and prose conditions](0025-decision-env-and-prose-conditions.md): IndexContext-first; Family A `! Host =`.
- [IndexRule / IndexContext model](0026-decision-indexrule-indexcontext-model.md): typed parse lifecycle ([ADR-0016](../../docs/adr/0016-parse-pipeline-order-and-raw-semantics.md), [ADR-0017](../../docs/adr/0017-structured-env-exception-indexcontext.md)).
- [Parse / compile package hygiene](0027-decision-parse-compile-package-hygiene.md): import seams; compile vs validate split; `asca_rules.yml`; position.in.
- [Inventory ok semantics](0028-decision-inventory-ok-semantics.md): `FAILED` / `OK` / `SKIPPED`; validate all targets.
- [Agent documentation](0029-decision-agent-documentation.md): GLOSSARY + SYSTEM + backlog closure checklist; plan indexes decisions.
- [Pipeline vs validate compile mode](0053-decision-compile-sample-mode-and-yaml-fields.md): `sample_alternatives`; no default YAML; explicit `--compiler-config`; v4 fields.
- [Structured rules side-by-side](0057-decision-structured-rules-side-by-side.md): greenfield **`StructuredRule`** model, `index_diachronica_structured.yml`, parity gate then delete legacy parser.
- [Structured rules phase-1 gates](0059-decision-structured-rules-phase1-gates.md): compact typed YAML, parity gates (inventory CSVs + per-rule `asca_rules.yml`), task **0060** before structured parse; ADR [0019](../../docs/adr/0019-structured-rules-typed-stages.md). (**0061** length migration: `wontfix`.)
- [Structured rules implementation breakdown](0062-decision-structured-rules-implementation-breakdown.md): ticket map **0063–0075**, sequencing, and phase-1 design rationale (Option A compile).

## Not yet specified

- **Post-parity compiler:** Option C native structured compile, retiring legacy `compile_rules`, and related refactors (phase 1 stops at Option A parity per **0059**; after tasks **0063–0074**).
- **Glossary / ADR fold at cutover:** amend ADR-0011 and primary docs when **0074** promotes structured SoT (spike [0058](../spikes/0058-structured-rules-migration.md) Q7 step 15).

## Out of scope

- Generative conlang modeling and PHOIBLE/WALS pipelines (separate feature plans **0004** and **0005**).

## Decisions

| Decision | Overview | Status |
|----------|----------|--------|
| [0015-decision-valid-asca-rule-strings.md](0015-decision-valid-asca-rule-strings.md) | Valid ASCA rule string shape and validation. | resolved |
| [0016-decision-yaml-sot-shape.md](0016-decision-yaml-sot-shape.md) | YAML SoT schema and **stages** spine. | resolved |
| [0017-decision-historical-fidelity-vs-validity.md](0017-decision-historical-fidelity-vs-validity.md) | Fidelity vs validity and correction workflow. | resolved |
| [0018-decision-abbreviations-and-class-letters.md](0018-decision-abbreviations-and-class-letters.md) | Abbreviations, features, class letters at compile. | resolved |
| [0019-decision-extract-only-ingest.md](0019-decision-extract-only-ingest.md) | Minimal HTML→YAML ingest bounds. | resolved |
| [0020-decision-validation-inventory.md](0020-decision-validation-inventory.md) | Full-index inventory and tracking. | resolved |
| [0021-decision-parse-time-correction-cluster.md](0021-decision-parse-time-correction-cluster.md) | Parse-time correction-pass cluster. | resolved |
| [0022-decision-series-and-section-mappings.md](0022-decision-series-and-section-mappings.md) | Series and **section_mappings** policy. | resolved |
| [0023-decision-optional-outputs-nested-sets.md](0023-decision-optional-outputs-nested-sets.md) | Optional outputs and nested sets. | resolved |
| [0024-decision-compile-segment-transforms.md](0024-decision-compile-segment-transforms.md) | Compile-time segment transforms. | resolved |
| [0025-decision-env-and-prose-conditions.md](0025-decision-env-and-prose-conditions.md) | Env, prose, identity exceptions (Family A). | resolved |
| [0026-decision-indexrule-indexcontext-model.md](0026-decision-indexrule-indexcontext-model.md) | IndexRule / IndexContext model. | resolved |
| [0027-decision-parse-compile-package-hygiene.md](0027-decision-parse-compile-package-hygiene.md) | Package seams and operator split (2026). | resolved |
| [0028-decision-inventory-ok-semantics.md](0028-decision-inventory-ok-semantics.md) | Inventory **ok** enum and validate targets. | resolved |
| [0029-decision-agent-documentation.md](0029-decision-agent-documentation.md) | Agent doc entry and closure. | resolved |
| [0011-decision-asca-grouping-insertion.md](0011-decision-asca-grouping-insertion.md) | Grouping letters on insertion rules. | ready |
| [0013-decision-section-mappings-feature-matrices.md](0013-decision-section-mappings-feature-matrices.md) | **section_mappings** feature matrices and YAML compile. | ready |
| [0014-decision-composed-chain-path-inventory-policy.md](0014-decision-composed-chain-path-inventory-policy.md) | Composed chain path inventory policy. | ready |
| [0053-decision-compile-sample-mode-and-yaml-fields.md](0053-decision-compile-sample-mode-and-yaml-fields.md) | Pipeline vs validate compile mode and v4 compiled-rule shape. | resolved |
| [0057-decision-structured-rules-side-by-side.md](0057-decision-structured-rules-side-by-side.md) | Greenfield structured **StructuredRule** YAML; side-by-side parity then cutover. | resolved |
| [0059-decision-structured-rules-phase1-gates.md](0059-decision-structured-rules-phase1-gates.md) | Parity gates, schema/YAML policy, rare notations; unblocks ADR 0019 and implementation. | resolved |
| [0062-decision-structured-rules-implementation-breakdown.md](0062-decision-structured-rules-implementation-breakdown.md) | Ticket breakdown and sequencing for structured stack (0057 / 0058 / 0059). | resolved |

## Tasks

| Task | Overview | Status |
|------|----------|--------|
| [0012-task-correction-pass-asca-grouping-insertion.md](0012-task-correction-pass-asca-grouping-insertion.md) | Correction pass: grouping on insertion rules after **0011**. | needs-detail |
| [0045-task-expected-underscore-syllable-compile-review.md](0045-task-expected-underscore-syllable-compile-review.md) | Classify `expected_underscore` failures; syllable-position compile fix families. | resolved |
| [0046-task-position-in-open-closed-syllable-scope.md](0046-task-position-in-open-closed-syllable-scope.md) | `position.in` open/closed → `<(..)_(..)>:[±F]` (F2). | resolved |
| [0047-task-whole-field-syllable-matrix-env-scope.md](0047-task-whole-field-syllable-matrix-env-scope.md) | Whole-field `U[±F]` env → underline scope (F1). | resolved |
| [0048-task-env-set-syllable-tail-projection.md](0048-task-env-set-syllable-tail-projection.md) | Syllable tails inside `:{…}:` env sets (F3). | resolved |
| [0049-task-syllable-compile-docs-alignment.md](0049-task-syllable-compile-docs-alignment.md) | Align `sound-change-applier.md` with syllable compile tests. | resolved |
| [0050-task-expected-underscore-env-prose-cluster.md](0050-task-expected-underscore-env-prose-cluster.md) | Unrelated `expected_underscore` U1–U7 disposition (prose/else/`//`). | resolved |
| [0051-task-segment-context-plus-hash-u-env-set.md](0051-task-segment-context-plus-hash-u-env-set.md) | Segment `context` + `position.in` `#U` → `:{…, #<…>}:` env set. | resolved |
| [0052-task-remove-rule-comment-phrases-summary.md](0052-task-remove-rule-comment-phrases-summary.md) | Remove `rule-comment-phrases.md` parse diagnostic and dead writer code. | resolved |
| [0055-task-compiler-config-merge-and-seed.md](0055-task-compiler-config-merge-and-seed.md) | CompilerConfig defaults ← YAML ← CLI; optional `seed`; remove inventory RNG constant. | resolved |
| [0054-task-compile-rules-sample-mode-v4-schema.md](0054-task-compile-rules-sample-mode-v4-schema.md) | Pipeline vs validate compile output; v4 structured `asca_rules.yml`. | resolved |
| [0056-task-env-stress-phrase-input-matrix.md](0056-task-env-stress-phrase-input-matrix.md) | Pass D3: env stress prose → comment + input `[±stress]`. | resolved |
| [0060-task-split-feature-mappings-parse-compile.md](0060-task-split-feature-mappings-parse-compile.md) | Split feature mappings: parse vs compile paths; blocks structured parser work. | resolved |
| [0061-task-length-mark-plus-long-feature.md](0061-task-length-mark-plus-long-feature.md) | Length `ː` → `+long` on legacy path before structured parser (after **0060**). | wontfix |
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
| [0074-task-structured-sot-cutover-and-delete-legacy-parse.md](0074-task-structured-sot-cutover-and-delete-legacy-parse.md) | Promote structured SoT; delete legacy ingest parser. | ready |
| [0075-task-docs-and-import-lint-hygiene.md](0075-task-docs-and-import-lint-hygiene.md) | Doc and lint drift from spike 0058 open question 8. | ready |
| [0076-task-structured-parity-residual-diffs.md](0076-task-structured-parity-residual-diffs.md) | Fix or ledger residual legacy-vs-structured parity diffs before cutover. | ready |

## Spikes

| Spike | Overview | Status |
|-------|----------|--------|
| [0032-spike-asca-rule-validity.md](0032-spike-asca-rule-validity.md) | ASCA rule string validity checklist and parse pipeline (0.10.2). | resolved |
| [0033-spike-positional-slots-and-identity-subscripts.md](0033-spike-positional-slots-and-identity-subscripts.md) | Index positional/identity subscripts → ASCA reference syntax. | resolved |
| [0034-spike-subscript-notation-index-asca-brassica.md](0034-spike-subscript-notation-index-asca-brassica.md) | Index subscript uses vs ASCA and Brassica surface syntax. | resolved |
| [0035-spike-asca-khoisan-click-representation.md](0035-spike-asca-khoisan-click-representation.md) | ASCA representation of Khoisan click segments. | resolved |
| [0036-spike-asca-class-letter-mappings.md](0036-spike-asca-class-letter-mappings.md) | Index class letters → ASCA group_mappings. | resolved |
| [0037-spike-asca-ejective-notation.md](0037-spike-asca-ejective-notation.md) | Index post-matrix ejective marks vs ASCA `[+cg]` / diacritic rules. | resolved |
| [0038-spike-index-feature-matrices-to-asca-targets.md](0038-spike-index-feature-matrices-to-asca-targets.md) | feature_mappings.csv schema and Index matrix → ASCA targets. | resolved |
| [0039-spike-index-syllable-position-u-hash.md](0039-spike-index-syllable-position-u-hash.md) | Index `#U` / `U#` syllable position → ASCA env structures. | resolved |
| [0040-spike-inter-segment-whitespace-phoneme-boundaries.md](0040-spike-inter-segment-whitespace-phoneme-boundaries.md) | Inter-segment whitespace and phoneme boundaries (ASCA/Brassica). | resolved |
| [0041-spike-io-optionals-asca-and-convention.md](0041-spike-io-optionals-asca-and-convention.md) | Index I/O optionals vs ASCA structures and convention. | resolved |
| [0042-spike-breve-vowel-notation.md](0042-spike-breve-vowel-notation.md) | Index breve vowel notation (`̆`) → ASCA representation. | resolved |
| [0043-spike-field-isolation-compile-validation.md](0043-spike-field-isolation-compile-validation.md) | Field-isolation compile validation (go-with-limits). | resolved |
| [0044-spike-asca-native-per-field-validation.md](0044-spike-asca-native-per-field-validation.md) | Native ASCA per-field validation fork effort sizing. | resolved |
| [0058-spike-structured-rules-migration.md](0058-spike-structured-rules-migration.md) | Construct inventory, schema, isolation map, migration checklist for structured rules. | resolved |
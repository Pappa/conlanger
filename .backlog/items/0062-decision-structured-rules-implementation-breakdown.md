Type: epic-duck:decision
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Ticket breakdown, sequencing, and design rationale for 0057 / 0058 / 0059 implementation.
Blocked by:

## Question

How should implementation of the side-by-side **StructuredRule** stack be split into backlog tickets, in what order, with what validation at each step — and why that shape over alternatives?

**Inputs (resolved policy):** [0057](0057-decision-structured-rules-side-by-side.md), [0058](../spikes/0058-structured-rules-migration.md), [0059](0059-decision-structured-rules-phase1-gates.md), [ADR 0019](../../docs/adr/0019-structured-rules-typed-stages.md). Prerequisite **[0060](0060-task-split-feature-mappings-parse-compile.md)** is **resolved**. **[0061](0061-task-length-mark-plus-long-feature.md)** is **`wontfix`** — not a gate.

## Answer

### Chosen software design (phase 1)

| Choice | Decision | Main alternative | Why this one |
| --- | --- | --- | --- |
| **Parse isolation** | Greenfield `conlanger.structured` — no imports from `ingest` / `compile` | Incremental refactor of `ingest` | 0057 forbids reuse of legacy parse passes; a side-by-side SoT needs a hard seam. |
| **Compile path** | **Option A:** `structured.render.legacy_strings` → existing `compile_rules` | **Option B:** port ~35 string passes to objects; **Option C:** native structured compile first | Option A gives parity signal fastest (~300–500 renderer lines vs thousands in compile). B/C stay post–phase-1 ([0059](0059-decision-structured-rules-phase1-gates.md)). |
| **Feature geometry** | Index feature names in structured YAML; mappings at **compile** via `config/compile/asca/feature_mappings.yml` | Apply `config/parser/feature_mappings.yml` at structured parse | Keeps SoT applier-neutral ([0058](../spikes/0058-structured-rules-migration.md) Q2; **0060** split). |
| **YAML shape** | Compact serialization (ADR-0019): bare literals, omitted single-slot `slots` | Always-tagged objects | Smaller files, closer ML ergonomics; custom dump/load required. |
| **Parity oracle** | Legacy `index_diachronica.yml` + `diagnostics/compile/` outputs | Byte-identical repo only | Structured path writes under `diagnostics/structured/` so legacy changelog and baselines stay untouched. |
| **Cutover gates** | ≥95% row match in **each** inventory CSV **and** ≥95% per-rule byte identity in `asca_rules.yml` (validate profile), plus **deviation ledger** | M1-only or byte-identical whole file as gate | 0059 / ADR-0019; byte-identical **file** rejected as sole gate (0058 Q6). |

### Work decomposition strategy

**Principles**

1. **Vertical slices by tier** — Each tier (T1 → T2 → T3 per 0058) adds parse + render coverage together so `compile_structured_rules` stays runnable and parity metrics move every merge.
2. **Cheap gates first** — 100% identity on `rule_id`, section keys, `raw`, `source`, `status` before investing in grammar edge cases; catches HTML/overlay bugs early.
3. **One script seam for compile** — `compile_structured_rules` lives in `scripts/` and may import `structured` + `compile`; packages stay isolated via import-linter.
4. **Cutover last** — Shared-code extraction and legacy `ingest` deletion only after 0059 gates and consumer updates; Option C compile is **not** in these tickets.

**Ticket map** (child tasks on plan **0003**)

| Task | Delivers | Primary validation |
| --- | --- | --- |
| [0063](0063-task-structured-package-scaffold.md) | `conlanger.structured` package, Pydantic models per ADR-0019, import-linter contract, doc skeletons, `SYSTEM.md` / `CONTEXT.md` links | `uv run check`; `uv run lint-imports`; model round-trip unit tests |
| [0064](0064-task-structured-config-loaders-and-validate-neutral-corrections.md) | Structured config loaders over shared `config/`; neutral `index_corrections` reader for `validate_rules` | Loader golden tests against committed YAML; validate runs without `load_parser_config` for corrections |
| [0065](0065-task-structured-html-overlays-and-identity-parity.md) | HTML→section tree (lxml), overlays, skip policy; `compare_structured_parity` identity gate | 100% match legacy on ids, `raw`, `source`, section metadata for all 9,201 rules |
| [0066](0066-task-structured-tier1-parse.md) | Tier-1 lexer/grammar, `create_structured_index`, `diagnostics/structured/parse/` | Tier-1 rule subset golden tests; structured YAML emitted for T1-heuristic corpus |
| [0067](0067-task-structured-tier1-render-and-compile-script.md) | Tier-1 `legacy_strings` renderer; `compile_structured_rules`; structured inventory dir defaults | E2E: structured YAML → `diagnostics/structured/compile/asca_rules.yml`; smoke validate |
| [0068](0068-task-structured-tier2-parse-and-render.md) | Matrices, subscripts, stress, `~`, `…`, nested sets, identity bindings | Expanded golden set; parity report vs legacy on T2 rules; no regression on T1 |
| [0069](0069-task-structured-tier3-parse-and-render.md) | Prose, `position` / `dialect`, `else`, `sporadic`, gloss strip; structured `Context` | T3 goldens; identity + inventory diff trend report |
| [0070](0070-task-structured-chains-alternatives-and-render.md) | Chains, optional outputs, parallel nulls, `alt_idx` / `step_idx` render fidelity | Validate-profile compile on multi-stage / alternative rules; inventory row fan-out matches legacy join |
| [0071](0071-task-structured-parity-burn-down-and-deviation-ledger.md) | Burn-down to 0059 gates; checked-in **deviation ledger** | Automated gate script or `compare_structured_parity` reports ≥95% on all four metrics |
| [0072](0072-task-structured-consumer-updates.md) | Notebooks + `sample_asca_guess_fixtures` read structured path or documented dual path | Notebook smoke / script tests pass against structured SoT |
| [0073](0073-task-neutral-extract-compile-ingest-shared-code.md) | Move shared helpers (`mappings`, `IndexContext`-like types, `flatten_nested_sets`, etc.) per 0058 Q7 step 12 | `uv run lint-imports` with no ignored `compile`→`ingest` imports; `uv run check` |
| [0074](0074-task-structured-sot-cutover-and-delete-legacy-parse.md) | Rename structured YAML to SoT; remove `conlanger.ingest` parser stack | Full `uv run check`; parity gates re-run; inventory baselines owner-approved |

**Optional parallel (not blocking structured parse):** [0075](0075-task-docs-and-import-lint-hygiene.md) — fix documented `compile`↔`ingest` drift and broken parser doc paths (0058 open question 8).

**Explicitly deferred (plan fog → future epic-duck / tasks):** Option C native structured compile; delete legacy `compile_rules`; numeric ML feature ids (plan **0005**).

### Execution order and dependencies

```text
0063 → 0064 → 0065 → 0066 → 0067 → 0068 → 0069 → 0070 → 0071
                                                      ↘
0075 (anytime after 0063)          0072 (after 0071 or late 0070)
0071 → 0073 → 0074
```

**Reasoning for order**

- **0063 before loaders** — Models and package boundary define loader return types and YAML I/O contracts.
- **0064 before HTML** — Overlays and `parser_config` need structured config types; neutral validate corrections avoids structured runs polluting legacy inventory summaries.
- **0065 before grammar** — Proves HTML and overlay parity without tokenizer risk; `compare_structured_parity` becomes the regression harness for all later tiers.
- **0066 before 0067** — Renderer tests need parsed `StructuredRule` instances; E2E compile before render exists only checks empty/error paths.
- **Tiers sequential** — T2/T3 depend on tokenizer and `Context` model extensions; parallelizing tiers splits the parity harness and duplicates fixture churn.
- **0070 after T3** — Chains and alternatives interact with env/exception shape and compile fan-out; fewer moving parts once prose and `else` behave.
- **0071 before cutover prep** — 0073/0074 assume gates are met or ledger-approved; moving ingest before parity invites large revert cost.
- **0073 before 0074** — Deleting `ingest` while `compile` still imports it breaks the tree; 0058 Q7 step 12 is a hard prerequisite to deletion.

### Alternatives considered for ticket sizing

| Approach | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| **One task per Q7 step (15 tickets)** | Fine-grained ownership | Overhead; many tasks fail INVEST “small” as *process* overhead | Rejected — merged to 12 deliverables |
| **Single “implement structured rules” task** | Simple backlog | Unestimable; no parity checkpoints | Rejected |
| **Split parse vs render per tier (6 tier tickets)** | Clear roles | Renderer tickets blocked with no E2E signal until paired merge | Rejected — combined per tier except foundation split (0065/0066/0067) for gate ordering |
| **Chosen: foundation (4) + tier vertical slices (4) + compile shape (1) + gates + consumers + cutover (2) + hygiene (1)** | Each merge moves metrics; `uv run check` always green | Slightly longer chain than maximal parallel | **Accepted** |

### Validation philosophy

- **Every task:** `uv run check` on the branch before close ([backlog.md](../../docs/agents/backlog.md)).
- **Foundation / tiers:** Golden fixtures derived from 0058 Q1 example `rule_id`s plus regression files under `tests/conlanger/structured/`.
- **Parity:** `compare_structured_parity` (or successor) reports identity, inventory CSV diff, and per-rule `asca_rules.yml` equality; failures attach to **deviation ledger** only with owner approval (0059).
- **Cutover:** No rename of committed `data/diachronica/index_diachronica.yml` until **0071** passes gates or ledger documents waivers.

## Comments

- Charted 2026-12-14 per epic-duck request; implements spike **Q7** steps 2–13 as tasks **0063–0074**, step 14–15 remain plan fog (Option C, glossary fold at cutover).
- **amigo-duck:** Approve — intent matches 0057–0059; ticket map testable; dependencies explicit.
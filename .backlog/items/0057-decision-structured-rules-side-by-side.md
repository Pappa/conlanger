Type: epic-duck:decision
Status: resolved
Plan: [0077-plan-structured-rules-migration.md](0077-plan-structured-rules-migration.md)
Overview: Greenfield structured **StructuredRule** YAML replaces string **stages** after side-by-side parity.
Blocked by:

## Question

How should sound-change rules be represented, built, and migrated from today’s string-based parse model to a versatile structured model suitable for downstream machine learning and full applier-neutral coverage?

## Answer

**Representation.** Each corpus rule is a **`StructuredRule`** (successor to **`IndexRule`** in the new stack). All rule parts are structured—not only segment literals:

- **`stages`**: ordered list of **stage columns** ([ADR-0011](../../docs/adr/0011-index-rule-stages.md)). Each column is an ordered list of typed **segments** (aligned slots for correspondence rules). Term **`stages`** is kept; do not rename to “spine”.
- **`env`** / **`exception`**: structured contexts (same role as today’s **`IndexContext`**, but segment-structured—not opaque strings only).
- **`raw`**: unchanged HTML-faithful line for provenance ([ADR-0016](../../docs/adr/0016-parse-pipeline-order-and-raw-semantics.md)).
- Applier-neutral throughout; ASCA only at compile ([ADR-0013](../../docs/adr/0013-parse-compile-validate.md)).
- Encode constructs explicitly in the model (e.g. optional length on vowels such as `a(ː)`), not opaque fallback blobs for parity work.

**Minimum segment / rule constructs (v1 ambition).** Literals; class letters with matrices; feature-only focus; boundaries/symbols; subscripts/collectives/series indices; env/exception segment sequences. Spike **[0058](0058-spike-structured-rules-migration.md)** produces a fuller inventory from the corpus.

**Numeric feature IDs for ML.** Out of scope here; structured YAML is enough for later featurization.

**Delivery strategy.** Side-by-side greenfield implementation:

- New code path isolated from **`conlanger.ingest`** parser passes—**no reuse** of existing ingest utils (e.g. bracket scanner, flatten passes). **Exception:** same **HTML input** and **`config/`** data files as today (spike lists each reused path).
- Output **`data/diachronica/index_diachronica_structured.yml`** (parallel SoT during development); same outer shell (`name`, `sections`, `rules`) with structured rule bodies and **no string `stages`**.
- New operator entrypoint (name TBD in spike; e.g. `create_structured_index`) and eventually a matching compile/validate path for structured YAML.
- **Parity gate:** same rule ids and section coverage; **validate inventory** equivalence **≥ 95%** `ok` alignment vs legacy path when both compile to ASCA. Spike estimates cost of byte-identical **`asca_rules.yml`**.
- After parity is confirmed, **delete** the legacy string-based parser and cut over SoT; until then legacy **`index_diachronica.yml`** remains operational.

**Documentation.** New docs under **`docs/`** only in **dedicated files**, clearly labeled as the side-by-side replacement implementation—not edits that blur legacy vs structured docs.

## Comments

- Shared understanding from epic-duck grilling, 2026-12-13.
- Sizing spike **[0058](0058-spike-structured-rules-migration.md)** resolved 2026-12-13 ([findings](../spikes/0058-structured-rules-migration.md)); open owner questions listed there before ADR 0019.
# Index rules store a `stages` list, not `input`/`output`

The cleaned rule index represents each Index Diachronica rule line as one index rule whose change spine is an ordered **`stages`** list of typed stages of segments ([ADR-0019](0019-structured-rules-typed-stages.md)): length 2 is a single step, length ≥ 3 is a chain, and `stages: []` with `status: skipped` is a hold-out. The YAML carries no `input`/`output`. Parse isolates at most one `env` and one `exception` on the rule, then splits the spine on every `→`. Compile expands the stages into adjacent ASCA pairs, stamping the same rule-level `env`/`exception` on each emitted step. Opaque strings exist only in the rendered document that compile reads.

## Considered Options

- **`input`/`output` strings with the chain inside `output`**: hides chain structure and forces first-versus-last arrow splitting.
- **Union `input: str | list[str]`**: dual meaning for `input`; every consumer branches on type.
- **Uniform `stages` for all rules (chosen)**: one shape; length encodes single step versus chain; compile expands adjacent pairs.

## Consequences

- Parse, compile, inventory, and docs all use `stages`; nothing reads `input`/`output` keys from the index.
- Field-isolation and any tooling that blames `input`/`output` must blame the **stage index** (or derived pair ends) instead.

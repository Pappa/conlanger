# Pydantic models for in-memory domain data

Python **`dataclasses`** are not used for domain types in this repository. **`pydantic.BaseModel`** (via shared bases in `conlanger.utils.models`) is the default for structured in-memory data: config rows, parse/compile intermediates, inventory rows, lexicon tokens, and YAML document shapes.

## Bases

| Class | Use |
| --- | --- |
| `StrictModel` | Mutable records; `extra="forbid"`. |
| `FrozenStrictModel` | Immutable value objects; `extra="forbid"`, `frozen=True`. |

Package-specific trees may re-export `StrictModel` (e.g. `conlanger.structured.models.segments`) but should not introduce parallel base types.

## When to use which

- **YAML / JSON / operator artifacts** — Pydantic models with validators; serialize via `model_dump` / project IO helpers.
- **Small compile-time IR nodes** (field tokens, bracket scanners with methods) — `FrozenStrictModel` or `StrictModel`; behaviour stays as methods on the model.
- **Plain dicts / tuples** — acceptable for purely local temporaries inside a single function; once a shape crosses a module boundary or appears in tests, promote it to a named model.

## Exemptions

- **Third-party code** and **generated stubs** are out of scope.
- **Pydantic `dataclass` decorator** (`pydantic.dataclasses`) is not used; prefer `BaseModel` for one consistent validation and serialization story.

## Consequences

- New agents and contributors should not introduce `@dataclass` in `src/conlanger/`.
- `docs/agents/coding-standards.md` references this ADR for review.
- Legacy module docstrings that say “dataclass” should be updated when touched.
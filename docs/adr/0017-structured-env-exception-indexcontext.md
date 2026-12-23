# Structured `env` and `exception` as `IndexContext` in the rule index

Rule-level **environment** and **exception** in the applier-neutral index are structured, not opaque Index-shaped strings. The index YAML stores each as a **`Context`**: typed segment patterns and bindings, plus optional `position` and `dialect` ([ADR-0019](0019-structured-rules-typed-stages.md)). The document rendered for compile carries a plain string, or an **`IndexContext`** mapping when `position` or `dialect` is present.

Each of `env` and `exception` is either **absent** or a `Context`. An **`IndexContext`**, the rendered mapping, has these keys:

| Key | Type | Role |
| --- | --- | --- |
| `context` | `str` (optional) | Structural / target Index material (`#_`, `V_C`, `C`, `{S,s,l̥}`, …) when not carried solely under `position` keys |
| `position` | `object` (optional) | Open map: any property name; each value is **`bool` \| `str` \| `list[str]`** |
| `dialect` | **`bool` \| `str` \| `list[str]`** (optional) | Dialect / region scope for this field |

Inclusive vs exclusive semantics for position and dialect come from **whether the object is on `env` or `exception`**, not from extra flags on `IndexContext`.

**Compile:** `position`, `dialect`, and `context` project to applier env/exception **strings** when `SoundChangeRule` is constructed. Neighbour templates (e.g. `C_, _C`) are not the only representation.

Illustrative `IndexContext` mappings:

```yaml
env:
  context: "#_"
  position:
    adjacent_to: C
  dialect: northern

env:
  position:
    adjacent_to:
      - N
      - V
    medial: true
  dialect:
    - west
    - gascon
```

Dialect lives on `IndexContext` only; there is no rule-level `applicability` field.

## Considered Options

- **Opaque strings only in YAML**: simple for compile; proximity and dialect stay in prose, manual mappings, or regex extractors.
- **Structured conditioning in YAML + compile-time string projection (chosen)**: applier-neutral, with no ASCA syntax in the index; the compile boundary is unchanged ([ADR-0014](0014-per-field-asca-compile.md)).
- **Parse-time expansion to neighbour templates in YAML**: rejected; keeps YAML relation-shaped and leaves template expansion to compile.
- **A separate top-level `position: {env?, exception?}` map**: rejected; `position` is a key on the env or exception object itself.

## Consequences

- Schema docs and the glossary describe `Context` (stored) and `IndexContext` (rendered).

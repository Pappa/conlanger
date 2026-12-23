# ASCA compile transforms run per field at SoundChangeRule construction

The applier-neutral index stays Index-shaped YAML (**stages**, optional env/exception). The ASCA **applier compiler** applies string transforms to **input**, **output**, **env**, and **exception** separately when constructing `SoundChangeRule`, then joins those already-compiled fields only when rendering `.rsca` text. That replaces join-then-rewrite on a single rule string.

## Considered Options

- **Join then rewrite** — matches `.rsca` layout; transforms can accidentally see separators; subscript expansion had to split the blob back into fields.
- **Per-field at instantiation (chosen)** — each field is a compile seam; join is render-only. Cross-field work (shared subscript `declared` set; optional-output / parallel-∅ alternatives) stays explicit on `SoundChangeRule`.

## Consequences

- `DiachronicSeries` still maps one **sound-change section** to compiled parts and expands **stages** into adjacent pairs. It does not detect **optional outputs**.
- Alternatives stay on `SoundChangeRule` (split raw I/O, then compile each peer). Inventory keeps reading `.alternatives`.
- Transform **functions** remain in `compile/asca/`; pydantic validators on the compile models orchestrate them (may change later).
- Brassica remains deferred ([ADR-0001](0001-sound-change-applier-backends.md)). The documented transform **order** ([sound-change-applier.md](../system/sound-change-applier.md)) applies per field.

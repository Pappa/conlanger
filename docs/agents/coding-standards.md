# Coding standards (review axis)

Judgement and mechanical expectations for `/code-review` **Standards**. Not a substitute for the automated gate (`uv run check`).

## Imports and package layers

- **No lazy imports** inside functions to paper over circular dependencies — propose a structural fix (move shared code to `utils`, narrow imports, split modules) before landing a large refactor.
- **Parse ↔ compile boundary:**
   - `conlanger.parse` (parse) and `conlanger.compile` must not import each other ([ADR-0019](../adr/0019-structured-rules-typed-stages.md)).
   - Both may import `conlanger.utils`.
   - `conlanger.validate` and scripts sit above them: `parse` and `compile` import neither. `utils` imports no other `conlanger` package.
   - Enforced by import-linter ([pyproject.toml](../../pyproject.toml) `[tool.importlinter]`). Narrative: [index-diachronica-parser.md](../system/index-diachronica-parser.md) § Package imports.

## Refactors

When the user asks for a substantial refactor, outline the structural proposal (modules, data flow, test plan) before rewriting wide swaths of code.

## Domain models

Use **Pydantic** (`StrictModel` / `FrozenStrictModel` from `conlanger.utils.models`) for in-memory data — not `dataclasses`. See [ADR-0020](../adr/0020-pydantic-domain-models.md).

## Mechanical gates

Python style and coverage: [DEV.md](../DEV.md).

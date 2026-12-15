# Structured rules overview

**Replacement implementation (in development).** Side-by-side with the legacy Index Diachronica parse ([index-diachronica-parser.md](./index-diachronica-parser.md)); see [ADR-0019](../adr/0019-structured-rules-typed-stages.md).

## Purpose

Greenfield package **`conlanger.structured`** holds typed **`stages`** (segment objects, not opaque strings) for **`index_diachronica_structured.yml`**. Phase 1 compile uses **Option A**: render to legacy-shaped strings, then the existing applier compile path ([structured-rules-compile.md](./structured-rules-compile.md)).

## Status

| Piece | State |
| --- | --- |
| Pydantic models + compact YAML I/O | scaffold ([0063](../../.backlog/items/0063-task-structured-package-scaffold.md)) |
| HTML parse, render, parity scripts | planned (0064–0074) |

## Related

- [Structured rules schema](./structured-rules-schema.md)
- [Structured rules parse](./structured-rules-parse.md)
- [Structured rules compile](./structured-rules-compile.md)
- Plan [0003](../../.backlog/items/0003-plan-cleaned-rule-index.md)
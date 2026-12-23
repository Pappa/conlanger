# Conlanger

Automatic and assisted conlang tooling: phoneme inventories, morphology/grammar parameters, and diachronic sound-change pipelines.

## Start here (agents)

1. **[GLOSSARY.md](GLOSSARY.md)** — domain vocabulary (use these terms in issues, docs, and tests).
2. **[docs/SYSTEM.md](docs/SYSTEM.md)** — system map; rule index pipeline is **parse → compile → validate**.
3. **[docs/DEV.md](docs/DEV.md)** — `uv run check`, pre-commit, ASCA fork install.
4. **Rule index effort** — feature plan [.backlog/items/0003-plan-cleaned-rule-index.md](.backlog/items/0003-plan-cleaned-rule-index.md) (decisions, tasks, spikes under `.backlog/`).

For cleaned-index YAML shape and SoT policy, read ADRs [0006](docs/adr/0006-html-source-of-truth-yaml-successor.md) (source of truth), [0011](docs/adr/0011-index-rule-stages.md) ( **`stages`** spine), [0013](docs/adr/0013-parse-compile-validate.md) (three stages), [0016](docs/adr/0016-parse-pipeline-order-and-raw-semantics.md) (**raw** semantics), [0017](docs/adr/0017-structured-env-exception-indexcontext.md) (**IndexContext**), [0019](docs/adr/0019-structured-rules-typed-stages.md) (typed **IndexRule**). For in-repo Python domain types, [0020](docs/adr/0020-pydantic-domain-models.md) (**Pydantic**, not dataclasses).

## Documentation

- [Project overview](docs/CONLANGER.md) — notebook narrative and generative pipeline background
- [System map](docs/SYSTEM.md)
- [Index Diachronica parse](docs/system/index-diachronica-parser.md)
- [Applier compile](docs/system/sound-change-applier.md)
- [Validate](docs/system/validate.md) — inventory, correction loop, compile validation
- [Rule index schema](docs/system/rule-index-schema.md) — typed YAML shape; [ADR-0019](docs/adr/0019-structured-rules-typed-stages.md)
- [Architectural decisions](docs/adr/)
- [Agent domain docs](docs/agents/domain.md)

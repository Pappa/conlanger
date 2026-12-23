# Applier-neutral rule index in YAML

Stored sound-change rules live as an **applier-neutral intermediate representation in YAML**. ASCA and Brassica are compile targets of that index, not owners of the canonical on-disk format.

The Index Diachronica HTML parser emits the neutral YAML index, and separate **applier compilers** produce ASCA- or Brassica-ready artifacts for execution and tests.

## Considered Options

- **ASCA-shaped index + adapters**: faster for ASCA work; makes Brassica a permanent second-class retrofit.
- **Applier-neutral YAML IR (chosen)**: one stored form; ASCA and Brassica both compile from it.
- **Keep raw Index Diachronica strings only**: maximum fidelity to the HTML; every applier re-parses linguistic notation.
- **Treat generated applier-native XML or YAML as the source of truth**: ties the index to one applier's syntax.

## Consequences

- Do not encode ASCA-only syntax (or Brassica-only syntax) as the only representable form in the YAML schema.
- ASCA execution and tests go through an ASCA compiler over the index.

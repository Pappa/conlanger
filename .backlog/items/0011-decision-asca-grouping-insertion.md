Type: epic-duck:decision
Status: resolved
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Decide compile policy for grouping letters on insertion rules.
Blocked by:

## Question

Insertion rules (`∅ → …`) with grouping letters or bare matrices on output or env fail compile (for example Cypriot-Arabic-∅ `incomplete_matrix`) while similar env shapes validate (for example Hidatsa-∅).

Lock applier-neutral representation and compile behavior for ASCA grouping on insertions before any correction pass. Distinguish env-driven failures from output-class failures using documented contrast examples. Unblocks [0012](0012-task-correction-pass-asca-grouping-insertion.md).

## Answer

**The inserted output is the cause. The environment is not.** ASCA cannot insert a class letter (`V`, `F`) or a bare feature matrix, because neither names one segment. `∅ > s / N_{O,r} // m_f` runs with its environment set and exception unchanged.

The error is raised only at run time, when a word matches the environment. `asca validate` accepts these rules. Six compiled rules have a class output:

| Rule | Compiled form | Inventory before the pass |
|------|---------------|---------------------------|
| Cypriot-Arabic-∅ | `∅ > F / N_{O,r} // m_f` | FAILED (probe word `ntu` matches) |
| Cherokee-∅ | `∅ > V:[+long, tone:45] / C_#` | OK (false) |
| Hidatsa-∅ | `∅ > V / x_k` | OK (false) |
| Ofo-∅ | `∅ > V / k_m` | OK (false) |
| Tutelo-∅ | `∅ > V / k_m` | OK (false) |
| Basque-∅_7 | `∅ > V / Vk_#` | OK (false) |

Policy:

1. **No representative segment.** Compile does not replace a class with a segment the source does not give.
2. **Correct only with evidence.** Correct a rule when the source names the inserted segment or segments. Otherwise hold it out with the reason `inserted segment unspecified` ([0017](0017-decision-historical-fidelity-vs-validity.md)).
3. **Static check in validate.** Validate flags every insertion with a class output, whatever the probe words contain. This is an ASCA limit, so the Index meaning and the compiled form stay as they are.
4. **Report.** `rule-inventory-summary.md` gets a section for these rules.

For Cypriot-Arabic-∅, `F` may be a source error for an inserted stop. This is not checked against Borg (1985), so the rule is not to be changed to a stop without that reference.

Type: task
Status: needs-triage
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Compile rules that act across a word boundary with ASCA's `##` syntax.

## Problem Statement

Some Index rules apply across a word boundary: a sound at the end of one word and the start of the next affect each other. ASCA writes this boundary as `##` ([Cross Word Boundary Operations](https://github.com/Girv98/asca-rust/blob/master/doc/doc.md#cross-word-boundary-operations)). `#` only means the start or end of a word.

The compiler does not use `##`. Three rules fail validation and three others pass but lose the cross-word meaning.

## Description

### Failing rules

| Rule | Index line | Compiled now | Candidate |
| --- | --- | --- | --- |
| `Jarawa-∅` | `∅ → a / h#_` | `∅ > a / h#_` (`segments_before_word`) | See the comment below |
| `Vedic-Sanskrit-s,ʂ` | `{s,ʂ} → h / _#C[- voice]` | `_#C:[- voice]` (`stuff_after_word_bound`) | `{s,ʂ} > h / _##C:[-voice]` |
| `Vedic-Sanskrit-s,ʂ_2` | `{s,ʂ} → r / _#C[+ voice]` | `_#C:[+ voice]` (`stuff_after_word_bound`) | `{s,ʂ} > r / _##C:[+voice]` |

### Passing rules that lose the cross-word meaning

| Rule | Index line | Compiled now | Candidate |
| --- | --- | --- | --- |
| `Proto-Finnish-xk` | `xk → kː` (even across word boundaries) | `xk > k:[+long]` | Keep it, and add `x > k / _(##)k` |
| `Falkirk-Scots-V` | `V → Ṽː / _nC` "(works across word boundaries)" | `V > ṽ:[+long] / _nC` | env `_(##)n(##)C` |
| `Egyptian-Arabic-∅` | `∅ → e / CVCC_CVCV` (applies across word boundaries) | `∅ > e / CVCC_CVCV` | Keep it, and add `∅ > e / CVCC_##CVCV` |

### Findings (ASCA 0.10.3, local fork)

Jarawa insertion:

| Rule | `mah ta` gives | `mahta` gives |
| --- | --- | --- |
| `∅ > a / h##_` | unchanged | unchanged |
| `∅ > a / h(##)_` | unchanged | `mahata` |
| `∅ > a / h_##` | `maha ta` | unchanged |

This three-rule sequence gives `mah ata`, and leaves `mahta` and `maha ta` unchanged:

```
∅ > a:[+nas, +long] / h_##
a:[+nas, +long]## > &
a:[+nas, +long] > [-nas, -long]
```

The compiler has no way to produce such a sequence for one Index rule today.

Other limits:

- An insertion across `##` applies only at the first boundary in a phrase. `mah mah ta` does not get both insertions. Substitutions (the Vedic rules) apply at every boundary.
- `(##)` also matches inside a word. For Vedic, `_(##)C:[-voice]` changes `saska` to `sahka`; `_##C:[-voice]` does not.
- `##` cannot be in an input that is replaced: `x##k > k:[+long]` is a runtime error, and `x(##)k` is a syntax error.
- The Falkirk candidate was tested with `V > [+long]`, not the full nasal output. The Egyptian candidate was tested only on `kapt badi`.

## Acceptance Criteria

Draft. Finalise after the maintainer confirms the expected behaviour.

1. `Jarawa-∅`, `Vedic-Sanskrit-s,ʂ` and `Vedic-Sanskrit-s,ʂ_2` pass validation.
2. Tests run the compiled rules with ASCA and check the input and output words the maintainer confirms.
3. Each of the three passing rules applies across a word boundary and still applies where it did before. A rule that ASCA cannot express has a stated reason in this ticket.
4. Committed diagnostics are regenerated, and `uv run check` passes.

## Out of scope

These fail with the same two failure classes, but `##` does not fix them. Their source lines are prose or have typos.

- `Unaaliq-Yup’ik-C` ("after #U")
- `Portuguese-V` (no `_` in the environment)
- `Portuguese-e,i` and `Portuguese-e,i_2` ("when between #U and U[+stress]")
- `Pre-Finnic-ŋ_2` ("else")

Rules marked "at word boundaries" already compile to `#_, _#` and do not need `##`.

## Comments

**2026-12-24:** The maintainer should confirm expected behaviour before the requirements are finalised.

Questions, with `|` as the gap between two words:

1. **Jarawa.** For `mah | ta`, which result is right: `mah | ata` (the `a` starts the second word) or `maha | ta` (the `a` ends the first word)? The first needs the three-rule sequence. The second needs one rule.
2. **Jarawa.** Should anything happen inside one word, such as `mahta`? The source note suggests not.
3. **Vedic.** For `sas | ka`, is `sah | ka` right? Should the `s` also change at the end of a phrase, with no next word?
4. **Insertion limit.** Is it acceptable that an inserting rule applies only at the first boundary in a phrase?

Type: task
Status: needs-triage
Plan: (unanchored)
Overview: Compile a prenasalised class letter (such as `ⁿS`) as one prenasalised segment, not a two-segment cluster.

> **Maintainer review needed:** the maintainer wants to review these requirements before work starts. Do not set this ticket to `ready` without that review.

## Problem Statement

`ⁿS → N / _#` (rule `Caaàc-ⁿS`) means "a prenasalised plosive becomes a nasal at the end of a word". It compiles to `N P > N / _#`, which means "a nasal followed by a plosive". The compiled rule changes `ant`, which it should not, and misses `aⁿt` and `aⁿd`, which it should change.

`S` means "Plosive" in Index Diachronica, so the change from `S` to ASCA `P` is correct. The fault is the next step, where `normalize_prenasal_prefix` turns `ⁿP` into `N P`.

## Description

Compile `ⁿ` before a class letter as one prenasalised segment, on both sides of a rule.

### Findings (ASCA 0.10.3)

- ASCA rejects `ⁿ` on a class letter (`ⁿP`).
- ASCA treats a prenasalised stop as `[+nasal]`. `P:[+nas]` matches `aⁿt`, `aⁿd`, `aᵐp`, `aᵐb`, `aᵑk` and `aᵑɡ`. It does not match the clusters or plain segments in `ant`, `an`, `at` or `am`.
- `P:[+nas] > [+son, +voice] / _#` gives `an`, `am` and `aŋ` from those words.
- `P:[+nas] > N / _#` is not enough: it turns `aⁿt` into a voiceless nasal (`an̥`).
- The output side (rules that **create** a prenasalised segment) has not been tested.

### Affected rule lines

| Side | Index line | Example rule ids |
| --- | --- | --- |
| Input | `ⁿS → N / _#`, `ⁿS → N / _Ṽ` | `Caaàc-ⁿS`, `Nyelâyu-ⁿS_2` |
| Output | `S → ⁿS / #NV_` | `Miami-Illinois-S` |
| Output | `NS → ⁿS` | `Proto-New-Caledonia-NS` |
| Output | `NVS → VⁿS / #_` | `Mpalican-NVS`, `Yinwum-NVS` |
| Output | `N[+ lenis] N[-lenis] → N[- lenis] ⁿS` | `Proto-Bantu_2-N+-lenis-N-lenis` |

> **Unconfirmed:** the maintainer is unsure that `P:[+nas]` represents a prenasalised plosive. It may instead just be a nasal plosive. Confirm this before building on the findings above.
>
> Evidence so far: `P:[+nas] > * / _#` deleted `aⁿt` to `a` and left words ending in `m`, `n`, `ŋ`, `ɲ`, `ɳ`, `ɴ`, `m̥` and `n̥` unchanged. This covers only the segments tested.

## Acceptance Criteria

1. A class letter with a `ⁿ` prefix compiles to one segment on the input side and on the output side.
2. Features already on the class (such as `ⁿT`, voiceless plosive) are kept.
3. A plain `NS` or `NP` in the Index line still compiles to two segments.
4. Tests run the compiled rules with ASCA and check these results:

| Side | Index line | Input word | Expected |
| --- | --- | --- | --- |
| Input | `ⁿS → N / _#` | `aⁿt`, `aⁿd` | `an` |
| Input | `ⁿS → N / _#` | `aᵐb` | `am` |
| Input | `ⁿS → N / _#` | `ant` | unchanged |
| Output | `S → ⁿS / #NV_` | `nat` | `naⁿt` |
| Output | `NS → ⁿS` | `ant` | `aⁿt` |
| Output | `NS → ⁿS` | `amb` | `aᵐb` |
| Output | `NVS → VⁿS / #_` | `nat` | `aⁿt` |

5. If ASCA cannot express an output-side rule, the rule is held out or fails with a stated reason. It does not compile to a cluster. The ticket records which rules these are.
6. The tests in `test_prenasal_prefix.py` that expect a cluster for a class letter are updated.
7. Committed diagnostics are regenerated, and `uv run check` passes.

## Questions for the maintainer

- Does `P:[+nas]` mean a prenasalised plosive, or a nasal plosive?
- Are the expected output-side results above correct, including that the stop keeps its voicing?
- In `NS → ⁿS`, what happens when the nasal and the plosive have different places (such as `amt`)?
- Is holding a rule out acceptable when ASCA cannot express it (criterion 5)?

## Out of scope

- `ⁿ` before an IPA letter (such as `ⁿs`, `ⁿʃ`, or the click rules with `ⁿǀʰ`). `ⁿQ` in the Khoisan click rules also needs a separate check.
- Changing the Index class letter mappings.

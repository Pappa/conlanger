import pytest

from conlanger.utils.transform_fields import (
    normalize_medial_env_field,
    normalize_stress_conditions,
)


@pytest.mark.parametrize(
    ("text", "expected_env", "expected_medial"),
    [
        ("medial", "", True),
        ("medially", "", True),
        ("medially,", "", True),
        ("  Medial  ", "", True),
        ("when medial", "", True),
        ("C[-voice]_n, when medial", "C[-voice]_n", True),
        ("_k, when medial", "_k", True),
        ("_#", "_#", False),
        ("ku_", "ku_", False),
    ],
)
def test_normalize_medial_env_field(text, expected_env, expected_medial):
    env, is_medial = normalize_medial_env_field(text)
    assert env == expected_env
    assert is_medial is expected_medial


@pytest.mark.parametrize(
    ("text", "expected_env", "expected_captures", "expected_matrix"),
    [
        (
            "V_V, when neither vowel is stressed",
            "V_V",
            ["when neither vowel is stressed"],
            None,
        ),
        ("_C(C), when stressed", "_C(C)", ["when stressed"], "[+stress]"),
        ("_$, when stressed", "_$", ["when stressed"], "[+stress]"),
        ("_N, when unstressed (?)", "_N", ["when unstressed (?)"], "[-stress]"),
        ("when unstressed", "when unstressed", [], None),
        (
            "when stressed unless primarily stressed",
            "when stressed unless primarily stressed",
            [],
            None,
        ),
        ("_# when unstressed", "_#", ["when unstressed"], "[-stress]"),
        ("_#, when unstressed", "_#", ["when unstressed"], "[-stress]"),
        ("C_# when unstressed", "C_#", ["when unstressed"], "[-stress]"),
        (
            "in open syllables, when stressed",
            "in open syllables",
            ["when stressed"],
            "[+stress]",
        ),
        ("short only when unstressed", "short only", ["when unstressed"], "[-stress]"),
        ("_j when stressed", "_j", ["when stressed"], "[+stress]"),
        ("l_ when unstressed", "l_", ["when unstressed"], "[-stress]"),
        (
            "_C(C), when stressed unless primarily stressed",
            "_C(C)",
            ["when stressed unless primarily stressed"],
            "[+stress]",
        ),
        ("_#", "_#", [], None),
    ],
)
def test_normalize_stress_conditions(
    text, expected_env, expected_captures, expected_matrix
):
    cleaned, captures, matrix = normalize_stress_conditions(text)
    assert cleaned == expected_env
    assert captures == expected_captures
    assert matrix == expected_matrix

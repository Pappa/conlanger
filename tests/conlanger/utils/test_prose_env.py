import pytest

from conlanger.utils.prose_env import (
    extract_position_from_context,
    normalize_bare_prose_position_env,
    normalize_prose_conditional_env_field,
)


@pytest.mark.parametrize(
    ("text", "expected_env", "expected_comment_part"),
    [
        ("the unstressed penult", "%_", "unstressed penult"),
        ("utterance-initially", "#_", "utterance-initially"),
        ("before modal suffixes", "_$", "before modal suffixes"),
        ("short only", "_", "short only"),
        ("syllables with /ɦ/", "_", "syllables with /ɦ/"),
        ("[-stress], but not in every case", "[-stress]", "but not in every case"),
        ("if the *a is not stressed", "_ *a[-stress]", "if the *a is not stressed"),
    ],
)
def test_normalize_prose_conditional_env_field(
    text, expected_env, expected_comment_part
):
    env, captures, _flags, _matrix = normalize_prose_conditional_env_field(text)
    assert env == expected_env
    assert any(expected_comment_part in fragment for fragment in captures)


@pytest.mark.parametrize(
    ("text", "expected_env", "sporadic"),
    [
        ("by analogy in some cases", "_", True),
        ("the name of the river", "_", True),
        ("a few data sets", "_", True),
        (
            "something to do with either back vowels or prefixes",
            "_",
            True,
        ),
        ("if /l/ is present in the same syllable", "_", True),
        (
            "V_V, where at least one of the vowels is nasalized",
            "V_V",
            False,
        ),
    ],
)
def test_normalize_prose_conditional_vague_and_where(text, expected_env, sporadic):
    env, captures, flags, _matrix = normalize_prose_conditional_env_field(text)
    assert env == expected_env
    assert bool(flags.get("sporadic")) is sporadic
    assert captures


def test_normalize_prose_conditional_bare_matrix_input_merge():
    env, _caps, _flags, matrix = normalize_prose_conditional_env_field("[-stress]")
    assert env == "[-stress]"
    assert matrix == "[-stress]"


def test_normalize_prose_conditional_empty():
    assert normalize_prose_conditional_env_field("") == ("", [], {}, None)


def test_normalize_prose_conditional_leading_stress_matrix():
    env, captures, _flags, matrix = normalize_prose_conditional_env_field(
        "[+stress], usually when Ḱ_"
    )
    assert env == "Ḱ_"
    assert matrix == "[+stress]"
    assert any("[+stress]" in fragment for fragment in captures)


@pytest.mark.parametrize(
    ("text", "expected_env", "expected_captures"),
    [
        ("final syllables", "U#", ["final syllables"]),
        ("in final syllables", "U#", ["in final syllables"]),
        ("syllable-finally", "U#", ["syllable-finally"]),
        ("syllable-final", "U#", ["syllable-final"]),
        ("unstressed syllables", "U[-stress]", ["unstressed syllables"]),
        ("in unstressed syllables", "U[-stress]", ["in unstressed syllables"]),
        ("stressed syllables", "U[+stress]", ["stressed syllables"]),
        ("in stressed syllables", "U[+stress]", ["in stressed syllables"]),
        (
            "accented or stressed monosyllables",
            "#U[+stress]#",
            ["accented or stressed monosyllables"],
        ),
        (
            "in accented or stressed monosyllables",
            "#U[+stress]#",
            ["in accented or stressed monosyllables"],
        ),
        ("not universal?", "_", ["not universal?"]),
        ("_k", "_k", []),
    ],
)
def test_normalize_bare_prose_position_env(text, expected_env, expected_captures):
    env, captures, flags = normalize_bare_prose_position_env(text)
    assert env == expected_env
    assert captures == expected_captures
    if text == "not universal?":
        assert flags == {"sporadic": True}
    else:
        assert flags == {}


@pytest.mark.parametrize(
    ("text", "expected_context", "expected_position"),
    [
        ("adjacent to C", None, {"adjacent_to": "C"}),
        ("adjacent to {s,z}", None, {"adjacent_to": "{s,z}"}),
        ("adjacent to V[+nasal]", None, {"adjacent_to": "V[+nasal]"}),
        ("adjacent to ŋ", None, {"adjacent_to": "ŋ"}),
        ("near u", None, {"near": "u"}),
        ("near {ħ,ʕ}", None, {"near": "{ħ,ʕ}"}),
        ("medially", None, {"medial": True}),
        ("when medial", None, {"medial": True}),
        (
            "C[-voice]_n, when medial",
            "C[-voice]_n",
            {"medial": True},
        ),
        ("_#", "_#", {}),
        ("O_ in #U", "O_", {"in": "#U"}),
        ("%u in #U", "%u", {"in": "#U"}),
        ("O_ in U#", "O_", {"in": "U#"}),
        ("in #U", None, {"in": "#U"}),
        ("", "", {}),
        ("in in #U", "in in #U", {}),
    ],
)
def test_extract_position_from_context(text, expected_context, expected_position):
    context, position = extract_position_from_context(text)
    assert context == expected_context
    assert position == expected_position


def test_extract_position_from_context_whitespace_only():
    context, position = extract_position_from_context("   ")
    assert context is None
    assert position == {}

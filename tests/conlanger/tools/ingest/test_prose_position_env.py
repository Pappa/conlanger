import pytest

from conlanger.ingest.models.index_models import IndexRule
from conlanger.ingest.utils.prose_position_env import (
    apply_prose_position_env_conditions,
    normalize_bare_prose_position_env,
)


@pytest.mark.parametrize(
    ("input", "expected"),
    [
        pytest.param(
            {"env": "final syllables"},
            {
                "env": "U#",
                "comment": "final syllables",
            },
            id="final syllables",  # is this correct?
        ),
        pytest.param(
            {"env": "not universal?"},
            {
                "env": "_",
                "comment": "not universal?",
                "sporadic": True,
            },
            id="not universal sets sporadic",
        ),
        pytest.param(
            {
                "env": "final syllables",
                "exception": "#U",
            },
            {
                "env": "final syllables",
                "exception": "#U",
            },
            id="deferred when exception is present",  # is this correct?
        ),
    ],
)
def test_apply_prose_position_env_conditions(input, expected):
    args = {
        "raw": "x",
        "source": "t",
    }
    rule = IndexRule(**args, **input)
    result = apply_prose_position_env_conditions(rule)
    assert result.to_index_dict() == {**expected, **args, "stages": []}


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

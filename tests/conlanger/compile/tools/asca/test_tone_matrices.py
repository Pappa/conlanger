"""Compile-time ASCA tone matrix attachment (ticket 62)."""

import pytest

from conlanger.compile.models.config import CompilerConfig
from conlanger.compile.models.rules import DiachronicSeries
from conlanger.compile.tools.asca.pipeline import compile_asca_rule_fields
from conlanger.compile.tools.asca.tone_matrices import normalize_asca_tone_matrices
from conlanger.utils.mappings import (
    FeatureMapping,
    normalize_feature_matrices_in_field,
)
from tests.conlanger.compile.tools.asca.asca_checks import (
    assert_series_valid_for_asca,
)


def _tone_feature_mappings() -> dict[str, FeatureMapping]:
    return {
        "falling tone": FeatureMapping(
            index_feature="falling tone",
            mapping_kind="tone",
            asca_target="51",
            confidence="high",
        ),
        "low falling tone": FeatureMapping(
            index_feature="low falling tone",
            mapping_kind="tone",
            asca_target="21",
            confidence="high",
        ),
    }


@pytest.mark.parametrize(
    ("input", "expected"),
    [
        ("V[tone:5]", "V:[tone:5]"),
        ("V:[+long][tone:51]", "V:[+long, tone:51]"),
        ("V:[+long][tone:21]", "V:[+long, tone:21]"),
        ("a:[+long][tone:35]", "a:[+long, tone:35]"),
        ("V:[+stress][tone:51]", "V:[+stress, tone:51]"),
        ("V:[tone:5]", "V:[tone:5]"),
        ("{C,#}V:[+long][tone:51]∅", "{C,#}V:[+long, tone:51]∅"),
        ("V:[+stress]ː[tone:51]", "V:[+stress]ː[tone:51]"),
    ],
)
def test_normalize_asca_tone_matrices(input, expected):
    assert normalize_asca_tone_matrices(input) == expected


def test_length_then_tone_merge_for_index_length_mark():
    mapped = normalize_feature_matrices_in_field(
        "Vː[+falling tone]",
        _tone_feature_mappings(),
    )
    assert mapped == "Vː[tone:51]"


def test_compile_stress_length_tone_merges():
    assert (
        compile_asca_rule_fields("V:[+stress]ː[tone:51]", "V")
        == "V:[+stress, +long, tone:51] > V"
    )


def test_cherokee_low_falling_tone_rule_validates():
    mappings = _tone_feature_mappings()
    stage = normalize_feature_matrices_in_field(
        "Vː[+low falling tone]",
        mappings,
    )
    section = {
        "index": "37.1.1",
        "section": "Proto-Iroquoian to Cherokee",
        "rules": [{"stages": ["Vʔ", stage], "env": "_C"}],
    }
    assert_series_valid_for_asca(
        DiachronicSeries(section, "asca", compiler_config=CompilerConfig())
    )

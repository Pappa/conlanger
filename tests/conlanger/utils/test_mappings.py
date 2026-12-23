"""Unit tests for ``conlanger.utils.mappings`` and compile position templates."""

from __future__ import annotations

import pytest

from conlanger.compile.models.config import CompilerConfig, PositionTemplates
from conlanger.utils.mappings import (
    FeatureMapping,
    merge_matrix_inners,
    normalize_feature_matrices_in_field,
)
from tests.fixtures.minimal_mappings import minimal_feature_mappings


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("", "", id="empty-text"),
        pytest.param("plain", "plain", id="empty-mappings-no-op"),
        pytest.param("C[+voiced]", "C[+voice]", id="rename-voiced"),
        pytest.param("N[-voiced]", "N[-voice]", id="rename-unvoiced"),
        pytest.param("C[+ sibilant]", "C[+strident]", id="rename-sibilant"),
        pytest.param("u[+short]", "u[-long]", id="rename-invert-short-u"),
        pytest.param("V[-short]", "V[+long]", id="rename-invert-short-v"),
        pytest.param("S[- glottalized]", "S[-glottal]", id="parse-rename-glottalized"),
        pytest.param(
            "V[+glottalized]", "V[+glottal]", id="parse-rename-glottalized-plus"
        ),
        pytest.param(
            "_CV[+close-mid](C)#",
            "_CV[-hi,-lo,+tense](C)#",
            id="bundle-close-mid",
        ),
        pytest.param(
            "_CV[+open-mid](C)#",
            "_CV[-hi,-lo,-tense](C)#",
            id="bundle-open-mid",
        ),
        pytest.param("V[-open]", "V[-lo]", id="rename-open"),
        pytest.param("V[-closed]", "V[-hi]", id="rename-closed"),
        pytest.param(
            "C:[+dental]", "C:[+cor,+anterior,+dist]", id="bundle-dental-colon"
        ),
        pytest.param(
            "_C[+dental]", "_C[+cor,+anterior,+dist]", id="bundle-dental-bracket"
        ),
        pytest.param("C:[+alveolar]", "C:[+cor,+anterior,-dist]", id="bundle-alveolar"),
        pytest.param("O:[+palatal]", "O:[+cor,+dist]", id="bundle-palatal-o"),
        pytest.param("_C[+palatal]", "_C[+cor,+dist]", id="bundle-palatal-c"),
        pytest.param("C:[+velar]", "C:[-fr,+bk,+hi,-lo]", id="bundle-velar"),
        pytest.param(
            "C[+velar]_C[+velar]",
            "C[-fr,+bk,+hi,-lo]_C[-fr,+bk,+hi,-lo]",
            id="bundle-velar-twice",
        ),
        pytest.param("Cʷ:[+uvular]", "Cʷ:[-fr,+bk,-hi,-lo]", id="bundle-uvular"),
        pytest.param("short u", "short u", id="no-bracket-unchanged"),
        pytest.param("V[+high tone]", "V[tone:5]", id="tone-high"),
        pytest.param("V[+low tone]", "V[tone:1]", id="tone-low"),
        pytest.param("V[+ falling tone]", "V[tone:51]", id="tone-falling"),
        pytest.param(
            "V:[+long][+low falling tone]",
            "V:[+long][tone:21]",
            id="tone-low-falling-in-matrix",
        ),
        pytest.param("aː[+high rising tone]", "aː[tone:35]", id="tone-high-rising"),
        pytest.param("V[+ low tone]", "V[tone:1]", id="tone-low-spaced"),
        pytest.param("V[+ high tone]", "V[tone:5]", id="tone-high-spaced"),
        pytest.param("V[- tone]", "V[- tone]", id="tone-negative-polarity-unchanged"),
        pytest.param(
            "V:[-falling tone]", "V:[-falling tone]", id="tone-minus-in-colon-matrix"
        ),
        pytest.param(
            "V:[+stress][-long -falling tone]",
            "V:[+stress][-long -falling tone]",
            id="tone-unmapped-name-unchanged",
        ),
    ],
)
def test_normalize_feature_matrices_in_field(text, expected):
    mappings = minimal_feature_mappings() if text != "plain" else {}
    assert normalize_feature_matrices_in_field(text, mappings) == expected


def test_normalize_feature_matrices_in_field_unknown_kind_unchanged():
    mappings = {
        "weird": FeatureMapping(
            index_feature="weird",
            mapping_kind="unknown_kind",
            asca_target="x",
            confidence="high",
        ),
    }
    assert normalize_feature_matrices_in_field("C[+weird]", mappings) == "C[+weird]"


def test_compiler_config_coerces_null_position_templates():
    config = CompilerConfig(position_templates=None)
    assert config.position_templates == PositionTemplates()


def test_position_templates_accepts_partial_mapping():
    templates = PositionTemplates.model_validate({"adjacent_to": "_{v}"})
    assert templates.adjacent_to == "_{v}"
    assert templates.near == "_,{v}"
    assert templates.in_ == "{v}"


def test_position_templates_in_alias_round_trip():
    templates = PositionTemplates.model_validate({"in": "within {v}"})
    assert templates.in_ == "within {v}"
    assert templates.model_dump(by_alias=True)["in"] == "within {v}"


@pytest.mark.parametrize(
    ("inner_a", "inner_b", "expected"),
    [
        ("", "+stress", "+stress"),
        ("+long", "", "+long"),
        ("+long,", " +stress", "+long, +stress"),
    ],
)
def test_merge_matrix_inners(inner_a, inner_b, expected):
    assert merge_matrix_inners(inner_a, inner_b) == expected

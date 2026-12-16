"""Tests for ``conlanger.structured.parse.grammar``."""

from __future__ import annotations

import pytest

from conlanger.structured.models.contexts import Binding
from conlanger.structured.models.segments import (
    BoundarySegment,
    ClassSegment,
    Feature,
    GapSegment,
    LiteralSegment,
    MatrixSegment,
    OptionalSegment,
    SetSegment,
    Subscript,
    VariationSegment,
)
from conlanger.structured.parse.grammar import RuleSurfaceParseError, parse_rule_surface


def test_parse_rule_surface_stem_and_word_boundaries_in_env() -> None:
    parsed = parse_rule_surface("t → k / #$")
    env = parsed.env
    assert env is not None
    seq = env.patterns[0]
    assert seq[0] == BoundarySegment(mark="word")
    assert seq[1] == BoundarySegment(mark="stem")


@pytest.mark.parametrize(
    ("working", "fragment"),
    [
        ("{ → ∅", "unclosed set"),
        ("( → ∅", "unclosed optional"),
        ("(ː) → b", "host literal"),
        ("a( → b", "unclosed optional modifier"),
    ],
)
def test_parse_rule_surface_errors(working: str, fragment: str) -> None:
    with pytest.raises(RuleSurfaceParseError, match=fragment):
        parse_rule_surface(working)


def test_parse_rule_surface_optional_modifier_on_literal() -> None:
    parsed = parse_rule_surface("a(ː) → e(ː)")
    first = parsed.stages[0].slots[0][0]
    assert isinstance(first, LiteralSegment)
    assert first.modifiers[0].optional is True


def test_parse_rule_surface_stores_index_feature_name(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    raw = surface_parse_golden_raw_by_rule_id["Proto-Omotic-VNC"]
    parsed = parse_rule_surface(raw)
    host = parsed.stages[1].slots[0][2]
    assert host == ClassSegment(
        value="C",
        features=[Feature(name="voiced", value="+")],
        matrix_text="+voiced",
    )


def test_parse_rule_surface_identity_exception_is_a_binding(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    raw = surface_parse_golden_raw_by_rule_id["Egypto-Berber-CVʕ"]
    parsed = parse_rule_surface(raw)
    assert parsed.exception is not None
    assert parsed.exception.bindings == [
        Binding(
            host=ClassSegment(value="C"),
            equals=[[LiteralSegment(value="ɡw")]],
        )
    ]


def test_parse_rule_surface_subscript_kinds(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    series = parse_rule_surface(
        surface_parse_golden_raw_by_rule_id["Proto-Omotic-dz-ʃ-tʃ"]
    )
    slot = series.stages[1].slots[1][0]
    assert slot == LiteralSegment(
        value="s", subscript=Subscript(kind="series", index=1)
    )
    positional = parse_rule_surface(
        surface_parse_golden_raw_by_rule_id["Proto-Chamic-C1C2"]
    )
    assert positional.stages[0].slots[0][0] == ClassSegment(
        value="C", subscript=Subscript(kind="slot", index=1)
    )
    identity = parse_rule_surface(surface_parse_golden_raw_by_rule_id["Chamorro-V0V0"])
    assert identity.stages[0].slots[0][0] == ClassSegment(
        value="V", subscript=Subscript(kind="identity", index=0)
    )
    nth = parse_rule_surface(surface_parse_golden_raw_by_rule_id["Comanche-s"])
    assert nth.env is not None
    assert nth.env.patterns[0][0] == ClassSegment(
        value="V", subscript=Subscript(kind="nth", index="n")
    )
    collective = parse_rule_surface(surface_parse_golden_raw_by_rule_id["Bench-sx"])
    assert collective.stages[0].slots[0][0] == LiteralSegment(
        value="s", subscript=Subscript(kind="collective", index="x")
    )


def test_parse_rule_surface_unclosed_feature_matrix_is_an_error() -> None:
    with pytest.raises(RuleSurfaceParseError, match="unclosed feature matrix"):
        parse_rule_surface("C[+voice → k")


def test_parse_rule_surface_stress_distributes_across_a_set() -> None:
    parsed = parse_rule_surface("”{a,b} → ə")
    members = parsed.stages[0].slots[0][0]
    assert isinstance(members, SetSegment)
    assert members.members[0][0] == LiteralSegment(value="a", stressed=True)
    assert members.members[1][0] == LiteralSegment(value="b", stressed=True)


def test_parse_rule_surface_matrix_token_shapes() -> None:
    parsed = parse_rule_surface("a → [+ long,tone:55,place]")
    matrix = parsed.stages[1].slots[0][0]
    assert isinstance(matrix, MatrixSegment)
    assert [(feature.value, feature.name) for feature in matrix.features] == [
        ("+ ", "long"),
        ("55", "tone"),
        ("", "place"),
    ]


def test_parse_rule_surface_stress_applies_inside_optional_variation() -> None:
    parsed = parse_rule_surface("”(a~b) → ə")
    outer = parsed.stages[0].slots[0][0]
    assert isinstance(outer, OptionalSegment)
    variation = outer.items[0]
    assert isinstance(variation, VariationSegment)
    assert variation.alternatives[0][0].stressed is True
    assert variation.alternatives[1][0].stressed is True


def test_parse_rule_surface_ascii_ellipsis_and_gap_optional_shapes() -> None:
    parsed = parse_rule_surface("a...b → c / _(…) _(…VC) _(...)")
    assert [segment.kind for segment in parsed.stages[0].slots[0]] == [
        "literal",
        "gap",
        "literal",
    ]
    pattern = parsed.env.patterns[0]
    assert pattern[1] == GapSegment()
    repeated = pattern[4]
    assert isinstance(repeated, OptionalSegment)
    assert repeated.items[0] == GapSegment()
    assert [segment.kind for segment in repeated.items[1:]] == ["class", "class"]
    assert pattern[7] == GapSegment()


def test_parse_rule_surface_focus_does_not_absorb_a_following_matrix() -> None:
    parsed = parse_rule_surface("a → b / _[+stress]")
    assert [segment.kind for segment in parsed.env.patterns[0]] == ["focus", "matrix"]


def test_parse_rule_surface_non_identity_bindings_stay_patterns() -> None:
    prose = parse_rule_surface("a → b / ! CC = NC or one")
    assert prose.exception.bindings == []
    assert prose.exception.patterns
    multi_host = parse_rule_surface("a → b / ! C a = k")
    assert multi_host.exception.bindings == []
    extra_equals = parse_rule_surface("a → b / ! C = a = b")
    assert extra_equals.exception.bindings == []
    broken_host = parse_rule_surface("a → b / ! { = a}")
    assert broken_host.exception.bindings == []
    assert broken_host.exception.patterns[0][0].kind == "set"


def test_parse_rule_surface_empty_matrix_stress_and_spine_errors() -> None:
    with pytest.raises(RuleSurfaceParseError, match="empty feature matrix"):
        parse_rule_surface("a → []")
    with pytest.raises(RuleSurfaceParseError, match="stress mark without a host"):
        parse_rule_surface("a → ”")
    with pytest.raises(RuleSurfaceParseError, match="bare modifier optional"):
        parse_rule_surface("a → b / _(ː)")
    with pytest.raises(RuleSurfaceParseError, match="cannot parse literal"):
        parse_rule_surface("₃ → a")
    with pytest.raises(RuleSurfaceParseError, match="empty spine"):
        parse_rule_surface("→")
    assert len(parse_rule_surface("a →").stages) == 1


def test_parse_rule_surface_tilde_inside_a_set_is_not_a_top_level_split() -> None:
    parsed = parse_rule_surface("{a~b} → c")
    stage = parsed.stages[0].slots[0][0]
    assert isinstance(stage, SetSegment)
    assert isinstance(stage.members[0][0], VariationSegment)
    empty_member = parse_rule_surface("{a,,b} → c")
    members = empty_member.stages[0].slots[0][0]
    assert isinstance(members, SetSegment)
    assert members.members[1] == []

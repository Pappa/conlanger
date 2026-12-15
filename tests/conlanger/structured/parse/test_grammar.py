"""Tests for ``conlanger.structured.parse.grammar``."""

from __future__ import annotations

import pytest

from conlanger.structured.models.segments import BoundarySegment, LiteralSegment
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

"""Tests for ``conlanger.structured.parse.grammar``."""

from __future__ import annotations

import pytest

from conlanger.structured.models.segments import BoundarySegment, LiteralSegment
from conlanger.structured.parse.grammar import (
    Tier1ParseError,
    parse_tier1_working_line_chain_aware,
)


def test_parse_tier1_parses_stem_and_word_boundaries_in_env() -> None:
    parsed = parse_tier1_working_line_chain_aware("t → k / #$")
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
def test_parse_tier1_parse_errors(working: str, fragment: str) -> None:
    with pytest.raises(Tier1ParseError, match=fragment):
        parse_tier1_working_line_chain_aware(working)


def test_parse_tier1_optional_modifier_on_literal() -> None:
    parsed = parse_tier1_working_line_chain_aware("a(ː) → e(ː)")
    first = parsed.stages[0].slots[0][0]
    assert isinstance(first, LiteralSegment)
    assert first.modifiers[0].optional is True

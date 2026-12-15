"""Tests for ``conlanger.structured.parse.build``."""

from __future__ import annotations

import pytest

from conlanger.structured.parse.build import (
    StructuredRuleBuildResult,
    build_structured_rule_from_surface,
    is_surface_parseable,
    normalize_ipa_text,
)
from conlanger.structured.parse.grammar import RuleSurfaceParseError, parse_rule_surface


def test_is_surface_parseable_blocks_matrix() -> None:
    ok, reason = is_surface_parseable("C[+voice] → k")
    assert not ok
    assert reason and reason.startswith("blocked:")


def test_is_surface_parseable_accepts_plain_spine() -> None:
    ok, reason = is_surface_parseable("t → k / _#")
    assert ok
    assert reason is None


def test_build_structured_rule_from_surface_parse_error() -> None:
    result = build_structured_rule_from_surface(
        rule_id="x",
        source="s",
        raw="not a rule",
        working_line="not a rule",
        ipa_mappings={},
    )
    assert isinstance(result, StructuredRuleBuildResult)
    assert not result.parsed
    assert result.skip_reason and "parse_error" in result.skip_reason


def test_normalize_ipa_text_replaces_longest_first() -> None:
    assert normalize_ipa_text("ab", {"a": "A", "ab": "AB"}) == "AB"


def test_parse_rule_surface_missing_arrow() -> None:
    with pytest.raises(RuleSurfaceParseError):
        parse_rule_surface("only literal")

"""Unit tests for Tier-1 eligibility and error paths."""

from __future__ import annotations

import pytest

from conlanger.structured.parse.build import (
    Tier1BuildResult,
    build_tier1_rule,
    is_tier1_eligible,
    normalize_ipa_text,
)
from conlanger.structured.parse.grammar import (
    Tier1ParseError,
    parse_tier1_working_line_chain_aware,
)
from conlanger.structured.parse.lexer import (
    char_kind,
    consumes_literal_grapheme,
    is_class_letter,
    is_modifier_only_optional,
)


def test_is_tier1_eligible_blocks_matrix() -> None:
    ok, reason = is_tier1_eligible("C[+voice] → k")
    assert not ok
    assert reason and reason.startswith("blocked:")


def test_is_tier1_eligible_accepts_plain() -> None:
    ok, reason = is_tier1_eligible("t → k / _#")
    assert ok
    assert reason is None


def test_build_tier1_rule_parse_error() -> None:
    result = build_tier1_rule(
        rule_id="x",
        source="s",
        raw="not a rule",
        working_line="not a rule",
        ipa_mappings={},
    )
    assert isinstance(result, Tier1BuildResult)
    assert not result.parsed
    assert result.skip_reason and "parse_error" in result.skip_reason


def test_normalize_ipa_text_replaces_longest_first() -> None:
    assert normalize_ipa_text("ab", {"a": "A", "ab": "AB"}) == "AB"


def test_parse_tier1_missing_arrow() -> None:
    with pytest.raises(Tier1ParseError):
        parse_tier1_working_line_chain_aware("only literal")


def test_lexer_helpers() -> None:
    assert is_class_letter("C")
    assert not is_class_letter("c")
    assert is_modifier_only_optional("ː")
    assert not is_modifier_only_optional("d")
    assert consumes_literal_grapheme("dz", 0) == 2
    assert consumes_literal_grapheme("s₃", 0) == 2
    assert char_kind("#", 0).name == "BOUNDARY"

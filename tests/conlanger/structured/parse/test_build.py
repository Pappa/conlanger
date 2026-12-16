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
from conlanger.structured.render.legacy_strings import render_legacy_rule_fields


def test_is_surface_parseable_accepts_feature_matrix() -> None:
    ok, reason = is_surface_parseable("C[+voice] → k")
    assert ok
    assert reason is None


def test_is_surface_parseable_accepts_prose_words() -> None:
    ok, reason = is_surface_parseable("t → k / if _#")
    assert ok
    assert reason is None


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


def test_combining_diacritics_map_with_their_base_letter() -> None:
    built = build_structured_rule_from_surface(
        rule_id="palatal",
        source="test",
        raw="ɡ́ʱ → ts",
        working_line="ɡ́ʱ → ts",
        ipa_mappings={"ɡ́": "ɡʲ", "ŋ̊": "ŋ[-voice]"},
    )
    assert built.parsed, built.skip_reason
    assert render_legacy_rule_fields(built.rule)["stages"] == ["ɡʲʱ", "ts"]

    ring = build_structured_rule_from_surface(
        rule_id="ring",
        source="test",
        raw="ŋ̊ → h",
        working_line="ŋ̊ → h",
        ipa_mappings={"ɡ́": "ɡʲ", "ŋ̊": "ŋ[-voice]"},
    )
    assert render_legacy_rule_fields(ring.rule)["stages"] == ["ŋ[-voice]", "h"]


def test_ipa_mappings_walk_modifiers_sets_variation_gaps_and_bindings() -> None:
    assert normalize_ipa_text("", {"ã": "a"}) == ""
    built = build_structured_rule_from_surface(
        rule_id="ipa-walk",
        source="test",
        raw="ã(ː) → {ã}(ʷ)~b / _(…ã) ! C = ã",
        working_line="ã(ː) → {ã}(ʷ)~b / _(…ã) ! C = ã",
        ipa_mappings={"ã": "a"},
    )
    assert built.parsed, built.skip_reason
    rendered = render_legacy_rule_fields(built.rule)
    assert rendered["stages"] == ["a(ː)", "{a}(ʷ)~b"]
    assert rendered["env"] == "_(…a)"
    assert rendered["exception"] == "C = a"
    unbalanced = build_structured_rule_from_surface(
        rule_id="bad-braces",
        source="test",
        raw="}{",
        working_line="}{",
        ipa_mappings={},
    )
    assert unbalanced.parsed is False
    assert unbalanced.skip_reason == "unbalanced_braces"

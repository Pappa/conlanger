"""Golden surface-parse cases from spike 0058 Q1 construct table."""

from __future__ import annotations

import pytest

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.models.segments import (
    BoundarySegment,
    ClassSegment,
    FocusSegment,
    LiteralSegment,
    Modifier,
    NullSegment,
    OptionalSegment,
    SetSegment,
    Stage,
)
from conlanger.structured.parse.build import (
    StructuredRuleBuildResult,
    build_structured_rule_from_surface,
)


def _legacy_raw(rule_id: str, raw_by_rule_id: dict[str, str]) -> str:
    try:
        return raw_by_rule_id[rule_id]
    except KeyError as exc:
        msg = f"rule_id not found in golden rules fixture: {rule_id}"
        raise KeyError(msg) from exc


def _parse(rule_id: str, raw_by_rule_id: dict[str, str]) -> StructuredRuleBuildResult:
    config = load_parser_config()
    raw = _legacy_raw(rule_id, raw_by_rule_id)
    working = raw
    if rule_id in config.corrections:
        working = config.corrections[rule_id]
    return build_structured_rule_from_surface(
        rule_id=rule_id,
        source="golden",
        raw=raw,
        working_line=working,
        ipa_mappings=config.resolved_ipa_mappings(),
    )


GOLDEN_RULE_IDS = (
    "Proto-Omotic-t",
    "Proto-Omotic-dʒ",
    "Proto-Omotic-dz-ʃ-tʃ",
    "Proto-Omotic-a",
    "Kafa-s",
    "Proto-Omotic-aː",
    "Cypriot-Arabic-w",
    "Proto-Omotic-ɬ",
    "Proto-Omotic-f",
    "Proto-Omotic-w",
    "Proto-Omotic-ʃ",
)


@pytest.mark.parametrize("rule_id", GOLDEN_RULE_IDS)
def test_golden_rule_ids_parse_to_typed_stages(
    rule_id: str, surface_parse_golden_raw_by_rule_id: dict[str, str]
) -> None:
    result = _parse(rule_id, surface_parse_golden_raw_by_rule_id)
    assert result.parsed, result.skip_reason
    assert result.rule.stages


def test_proto_omotic_t_structure(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    result = _parse("Proto-Omotic-t", surface_parse_golden_raw_by_rule_id)
    rule = result.rule
    assert rule.stages == [
        Stage(slots=[[LiteralSegment(value="t")]]),
        Stage(slots=[[NullSegment()]]),
    ]
    assert rule.env is not None
    env_seq = rule.env.patterns[0]
    assert isinstance(env_seq[0], FocusSegment)
    assert env_seq[1] == LiteralSegment(value="s")
    assert env_seq[2] == BoundarySegment(mark="word")


def test_proto_omotic_a_set_env(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    result = _parse("Proto-Omotic-a", surface_parse_golden_raw_by_rule_id)
    rule = result.rule
    assert rule.stages[1].slots[0][0] == LiteralSegment(value="o")
    env_seq = rule.env.patterns[0]  # type: ignore[union-attr]
    assert env_seq[0] == BoundarySegment(mark="word")
    assert env_seq[1] == ClassSegment(value="C")
    assert env_seq[2] == LiteralSegment(value="w")
    assert isinstance(env_seq[3], FocusSegment)
    member_set = env_seq[4]
    assert isinstance(member_set, SetSegment)
    assert isinstance(member_set.members[0][0], OptionalSegment)
    assert member_set.members[1][0] == LiteralSegment(value="s₃")


def test_kafa_s_exception(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    result = _parse("Kafa-s", surface_parse_golden_raw_by_rule_id)
    rule = result.rule
    assert rule.env is None
    assert rule.exception is not None
    exc = rule.exception.patterns[0]
    assert exc[0] == ClassSegment(value="V")
    assert isinstance(exc[1], FocusSegment)


def test_cypriot_arabic_syllable_boundary(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    result = _parse("Cypriot-Arabic-w", surface_parse_golden_raw_by_rule_id)
    rule = result.rule
    env_seq = rule.env.patterns[0]  # type: ignore[union-attr]
    assert env_seq[0] == FocusSegment()
    assert env_seq[1] == BoundarySegment(mark="syllable")


def test_proto_omotic_optional_length_modifier(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    result = _parse("Proto-Omotic-aː", surface_parse_golden_raw_by_rule_id)
    rule = result.rule
    first = rule.stages[0].slots[0][0]
    assert isinstance(first, LiteralSegment)
    assert first.value == "a"
    assert first.modifiers == [Modifier(value="ː", optional=True)]

"""Unit tests for Tier-1 legacy string rendering."""

from __future__ import annotations

import pytest

from conlanger.structured.models.contexts import Context
from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    Feature,
    LiteralSegment,
    MatrixSegment,
    Modifier,
    Stage,
)
from conlanger.structured.render.legacy_strings import (
    Tier1RenderError,
    render_legacy_index_rule,
    render_legacy_rule_fields,
    structured_index_to_legacy_document,
)


def test_render_skipped_rule_has_empty_stages() -> None:
    rule = StructuredRule(
        rule_id="held-out",
        source="x",
        raw="prose",
        status="skipped",
        comment="note",
    )
    fields = render_legacy_rule_fields(rule)
    assert fields == {"stages": [], "env": None, "exception": None}


def test_render_literal_with_required_modifier() -> None:
    rule = StructuredRule(
        rule_id="sub",
        source="x",
        raw="s₁",
        stages=[
            Stage(slots=[[LiteralSegment(value="s", modifiers=[Modifier(value="₁")])]])
        ],
    )
    assert render_legacy_rule_fields(rule)["stages"] == ["s₁"]


def test_render_env_with_position_returns_mapping() -> None:
    rule = StructuredRule(
        rule_id="pos",
        source="x",
        raw="a → b / _",
        stages=[
            Stage(slots=[[LiteralSegment(value="a")]]),
            Stage(slots=[[LiteralSegment(value="b")]]),
        ],
        env=Context(patterns=[[LiteralSegment(value="_")]], position={"in": True}),
    )
    env = render_legacy_rule_fields(rule)["env"]
    assert isinstance(env, dict)
    assert env["context"] == "_"
    assert env["position"] == {"in": True}


def test_matrix_segment_raises_tier1_render_error() -> None:
    rule = StructuredRule(
        rule_id="mx",
        source="x",
        raw="a:[+v] → b",
        stages=[
            Stage(slots=[[MatrixSegment(features=[Feature(name="+v", value="")])]])
        ],
    )
    with pytest.raises(Tier1RenderError):
        render_legacy_rule_fields(rule)


def test_structured_index_to_legacy_document_round_trip_shape() -> None:
    document = StructuredIndex(
        name="Index Diachronica",
        sections=[
            StructuredSection(
                section="S",
                index="1",
                rules=[
                    StructuredRule(
                        rule_id="r0",
                        source="html:1",
                        raw="a → b",
                        stages=[
                            Stage(slots=[[LiteralSegment(value="a")]]),
                            Stage(slots=[[LiteralSegment(value="b")]]),
                        ],
                    )
                ],
            )
        ],
    )
    legacy = structured_index_to_legacy_document(document)
    rule = legacy["sections"][0]["rules"][0]
    assert rule["stages"] == ["a", "b"]
    rendered = render_legacy_index_rule(document.sections[0].rules[0])  # type: ignore[index]
    assert rendered["stages"] == ["a", "b"]

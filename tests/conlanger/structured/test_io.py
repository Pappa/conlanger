"""Compact YAML round-trip for structured rules (ADR-0019)."""

from __future__ import annotations

import pytest
import yaml
from pydantic import ValidationError

from conlanger.structured.io import (
    dump_structured_rule,
    load_structured_rule,
)
from conlanger.structured.models.contexts import Context
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    BoundarySegment,
    FocusSegment,
    LiteralSegment,
    Modifier,
    NullSegment,
    SetSegment,
    Stage,
)


def test_adr_compact_chain_stages_round_trip() -> None:
    """``stages: ["t", null]`` — one plain literal per single-slot stage."""
    rule = StructuredRule(
        rule_id="Proto-Omotic-t",
        source="test",
        raw="t → ∅",
        stages=[
            Stage(slots=[[LiteralSegment(value="t")]]),
            Stage(slots=[[NullSegment()]]),
        ],
    )
    text = dump_structured_rule(rule)
    parsed = yaml.safe_load(text)
    assert parsed["stages"] == ["t", None]

    restored = load_structured_rule(text)
    assert restored == rule


def test_single_slot_sequence_compact_list() -> None:
    rule = StructuredRule(
        rule_id="seq",
        source="test",
        raw="t d → x",
        stages=[Stage(slots=[[LiteralSegment(value="t"), LiteralSegment(value="d")]])],
    )
    text = dump_structured_rule(rule)
    assert yaml.safe_load(text)["stages"] == [["t", "d"]]
    assert load_structured_rule(text) == rule


def test_multi_slot_stage_uses_slots_wrapper() -> None:
    rule = StructuredRule(
        rule_id="parallel",
        source="test",
        raw="dz ʃ → ʒ s",
        stages=[
            Stage(
                slots=[
                    [LiteralSegment(value="dz")],
                    [LiteralSegment(value="ʃ")],
                ]
            )
        ],
    )
    text = dump_structured_rule(rule)
    assert yaml.safe_load(text)["stages"] == [{"slots": [["dz"], ["ʃ"]]}]
    assert load_structured_rule(text) == rule


def test_modifiers_and_env_compact_tokens() -> None:
    rule = StructuredRule(
        rule_id="Proto-Omotic-aː",
        source="test",
        raw="a(ː) → e(ː) / _{ʕ,q}$",
        stages=[
            Stage(
                slots=[
                    [
                        LiteralSegment(
                            value="a",
                            modifiers=[Modifier(value="ː", optional=True)],
                        )
                    ]
                ]
            ),
            Stage(
                slots=[
                    [
                        LiteralSegment(
                            value="e",
                            modifiers=[Modifier(value="ː", optional=True)],
                        )
                    ]
                ]
            ),
        ],
        env=Context(
            patterns=[
                [
                    FocusSegment(),
                    SetSegment(
                        members=[
                            [LiteralSegment(value="ʕ")],
                            [LiteralSegment(value="q")],
                        ]
                    ),
                    BoundarySegment(mark="stem"),
                ]
            ]
        ),
    )
    text = dump_structured_rule(rule)
    loaded = yaml.safe_load(text)
    assert loaded["stages"][0]["kind"] == "literal"
    assert loaded["stages"][0]["modifiers"] == [{"value": "ː", "optional": True}]
    assert loaded["env"]["patterns"][0] == [
        "_",
        {"kind": "set", "members": [["ʕ"], ["q"]]},
        "$",
    ]

    restored = load_structured_rule(text)
    assert restored == rule


def test_forbid_extra_keys_on_rule() -> None:
    with pytest.raises(ValidationError):
        StructuredRule.model_validate(
            {
                "rule_id": "x",
                "source": "s",
                "raw": "r",
                "unexpected": True,
            }
        )

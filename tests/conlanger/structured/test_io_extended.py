"""Additional I/O coverage for compact YAML edge cases."""

from __future__ import annotations

import pytest

from conlanger.structured.io import (
    dump_structured_index,
    dump_structured_rule,
    load_structured_index,
    load_structured_rule,
    segment_from_structure,
    segment_to_structure,
)
from conlanger.structured.models.contexts import Binding, Context
from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    BoundarySegment,
    ClassSegment,
    Feature,
    GapSegment,
    LiteralSegment,
    MatrixSegment,
    OptionalSegment,
    Stage,
    SyllableSegment,
    VariationSegment,
)


def test_index_document_round_trip() -> None:
    document = StructuredIndex(
        name="Index Diachronica",
        sections=[
            StructuredSection(
                section="Test",
                index="1.",
                rules=[
                    StructuredRule(
                        rule_id="r1",
                        source="html",
                        raw="t → d",
                        stages=[
                            Stage(slots=[[LiteralSegment(value="t")]]),
                            Stage(slots=[[LiteralSegment(value="d")]]),
                        ],
                    )
                ],
            )
        ],
    )
    text = dump_structured_index(document)
    restored = load_structured_index(text)
    assert restored == document


def test_segment_structure_primitives() -> None:
    assert segment_to_structure(BoundarySegment(mark="word")) == "#"
    assert segment_from_structure("#") == BoundarySegment(mark="word")
    assert segment_to_structure(ClassSegment(value="V")) == {
        "kind": "class",
        "value": "V",
    }


def test_matrix_optional_variation_gap_round_trip() -> None:
    rule = StructuredRule(
        rule_id="rich",
        source="s",
        raw="raw",
        stages=[
            Stage(
                slots=[
                    [
                        MatrixSegment(features=[Feature(name="voiced", value="+")]),
                        OptionalSegment(items=[LiteralSegment(value="a")]),
                        VariationSegment(
                            alternatives=[
                                [LiteralSegment(value="a")],
                                [LiteralSegment(value="b")],
                            ]
                        ),
                        GapSegment(repeat_of=LiteralSegment(value="V")),
                    ]
                ]
            )
        ],
        env=Context(
            bindings=[
                Binding(
                    host=ClassSegment(value="C"),
                    equals=[[LiteralSegment(value="ɡw")]],
                )
            ],
            position={"medial": True},
            dialect="Iraqi",
        ),
    )
    text = dump_structured_rule(rule)
    assert load_structured_rule(text) == rule


def test_syllable_segment_with_features() -> None:
    segment = SyllableSegment(features=[Feature(name="stress", value="-")])
    structure = segment_to_structure(segment)
    assert structure == {
        "kind": "syllable",
        "features": [{"name": "stress", "value": "-"}],
    }
    assert segment_from_structure(structure) == segment


def test_load_rule_rejects_non_mapping() -> None:
    with pytest.raises(TypeError, match="mapping"):
        load_structured_rule("- just a list\n")


def test_segment_from_structure_rejects_unknown_type() -> None:
    with pytest.raises(TypeError, match="unsupported segment structure"):
        segment_from_structure(42)

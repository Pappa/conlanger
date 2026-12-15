"""Typed segment union for structured rule stages (ADR-0019)."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Seq = list["Segment"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Modifier(StrictModel):
    """Length, secondary articulation, or other postfix on an atom."""

    value: str
    optional: bool = False


class Feature(StrictModel):
    """Index distinctive-feature name and polarity or tone value."""

    name: str
    value: str


class Subscript(StrictModel):
    kind: Literal["series", "slot", "identity", "collective", "nth"]
    index: int | str | None = None


class AtomFields(StrictModel):
    modifiers: list[Modifier] = Field(default_factory=list)
    subscript: Subscript | None = None
    features: list[Feature] | None = None
    stressed: bool | None = None


class LiteralSegment(AtomFields):
    kind: Literal["literal"] = "literal"
    value: str


class ClassSegment(AtomFields):
    kind: Literal["class"] = "class"
    value: str


class MatrixSegment(StrictModel):
    kind: Literal["matrix"] = "matrix"
    features: list[Feature]


class NullSegment(StrictModel):
    kind: Literal["null"] = "null"


class BoundarySegment(StrictModel):
    kind: Literal["boundary"] = "boundary"
    mark: Literal["word", "stem", "syllable"]


class SyllableSegment(StrictModel):
    kind: Literal["syllable"] = "syllable"
    features: list[Feature] | None = None


class FocusSegment(StrictModel):
    kind: Literal["focus"] = "focus"


class SetSegment(StrictModel):
    kind: Literal["set"] = "set"
    members: list[Seq]


class OptionalSegment(StrictModel):
    kind: Literal["optional"] = "optional"
    items: Seq


class GapSegment(StrictModel):
    kind: Literal["gap"] = "gap"
    repeat_of: Segment | None = None


class VariationSegment(StrictModel):
    kind: Literal["variation"] = "variation"
    alternatives: list[Seq]


Segment = Annotated[
    LiteralSegment
    | ClassSegment
    | MatrixSegment
    | NullSegment
    | BoundarySegment
    | SyllableSegment
    | FocusSegment
    | SetSegment
    | OptionalSegment
    | GapSegment
    | VariationSegment,
    Field(discriminator="kind"),
]


class Stage(StrictModel):
    """One step on the rule spine; parallel correspondence uses multiple slots."""

    slots: list[Seq]

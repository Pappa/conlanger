"""Typed segment union for structured rule stages (ADR-0019)."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from conlanger.utils.models import StrictModel

Seq = list["Segment"]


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


# Digit marks are series on literals and slot on class letters.
SUBSCRIPT_BY_MARK: dict[str, tuple[str, int | str]] = {
    "₀": ("identity", 0),
    "₁": ("digit", 1),
    "₂": ("digit", 2),
    "₃": ("digit", 3),
    "₄": ("digit", 4),
    "₅": ("digit", 5),
    "₆": ("digit", 6),
    "₇": ("digit", 7),
    "₈": ("digit", 8),
    "₉": ("digit", 9),
    "ₓ": ("collective", "x"),
    "ₙ": ("nth", "n"),
}


def subscript_mark(kind: str, index: int | str | None) -> str:
    """Index character for a parsed subscript, or ``\"\"`` when it has no mark."""
    if kind in {"identity", "collective", "nth"}:
        for mark, (stored_kind, _) in SUBSCRIPT_BY_MARK.items():
            if stored_kind == kind:
                return mark
    if isinstance(index, int):
        for mark, (stored_kind, stored_index) in SUBSCRIPT_BY_MARK.items():
            if stored_kind == "digit" and stored_index == index:
                return mark
    return ""


class AtomFields(StrictModel):
    modifiers: list[Modifier] = Field(default_factory=list)
    subscript: Subscript | None = None
    features: list[Feature] | None = None
    # Index bracket interior, kept so render can preserve spacing (``- long``).
    matrix_text: str | None = None
    # True when the matrix was written ``:[…]`` rather than ``[…]``.
    matrix_colon: bool = False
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
    matrix_text: str | None = None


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
    modifiers: list[Modifier] = Field(default_factory=list)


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

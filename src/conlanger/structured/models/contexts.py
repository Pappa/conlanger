"""Structured environment and exception (ADR-0017 successor for structured YAML)."""

from __future__ import annotations

from pydantic import Field

from conlanger.structured.models.segments import Segment, Seq, StrictModel

PositionValue = bool | list[Seq]
DialectValue = bool | str | list[str]


class Binding(StrictModel):
    """Identity-style exception host (e.g. ``! C = ɡw``)."""

    host: Segment
    equals: list[Seq]


class Context(StrictModel):
    patterns: list[Seq] = Field(default_factory=list)
    bindings: list[Binding] = Field(default_factory=list)
    position: dict[str, PositionValue] | None = None
    dialect: DialectValue | None = None

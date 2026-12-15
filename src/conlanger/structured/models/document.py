"""Top-level structured index document."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import StrictModel


class StructuredSection(StrictModel):
    section: str
    index: str
    citation: str | None = None
    comments: list[str] | None = None
    rules: list[StructuredRule] | None = None
    status: Literal["skipped"] | None = None


class StructuredIndex(StrictModel):
    name: str
    sections: list[StructuredSection] = Field(default_factory=list)

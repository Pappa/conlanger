"""Top-level rule index document."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from conlanger.parse.models.rule import IndexRule
from conlanger.parse.models.segments import StrictModel


class IndexSection(StrictModel):
    section: str
    index: str
    citation: str | None = None
    comments: list[str] | None = None
    rules: list[IndexRule] | None = None
    status: Literal["skipped"] | None = None


class IndexDocument(StrictModel):
    name: str
    sections: list[IndexSection] = Field(default_factory=list)

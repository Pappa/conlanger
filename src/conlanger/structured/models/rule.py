"""Single corpus rule with typed ``stages``."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from conlanger.structured.models.contexts import Context
from conlanger.structured.models.segments import Stage, StrictModel


class StructuredRule(StrictModel):
    rule_id: str
    source: str
    raw: str
    stages: list[Stage] = Field(default_factory=list)
    env: Context | None = None
    exception: Context | None = None
    comment: str | None = None
    sporadic: bool | None = None
    status: Literal["skipped"] | None = None

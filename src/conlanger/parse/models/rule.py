"""Single corpus rule with typed ``stages``."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from conlanger.parse.models.contexts import Context
from conlanger.parse.models.segments import Stage, StrictModel


class IndexRule(StrictModel):
    rule_id: str
    source: str
    raw: str
    stages: list[Stage] = Field(default_factory=list)
    env: Context | None = None
    exception: Context | None = None
    comment: str | None = None
    sporadic: bool | None = None
    status: Literal["skipped"] | None = None

"""Shared Pydantic model bases (see ADR-0020)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Domain object with no extra keys (default for in-repo models)."""

    model_config = ConfigDict(extra="forbid")


class FrozenStrictModel(StrictModel):
    """Immutable ``StrictModel`` (hashable when all fields are hashable)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

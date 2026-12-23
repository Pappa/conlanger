"""Env/exception mapping shape that the rendered index hands to compile."""

from __future__ import annotations

from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    SerializerFunctionWrapHandler,
    model_serializer,
)

PositionValue = bool | str | list[str]
DialectValue = bool | str | list[str]


class IndexContext(BaseModel):
    """Structured environment or exception (ADR-0017)."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    context: str | None = None
    position: dict[str, PositionValue] | None = None
    dialect: DialectValue | None = None

    @model_serializer(mode="wrap")
    def serialize_model(
        self, handler: SerializerFunctionWrapHandler
    ) -> str | dict[str, Any]:
        if self.position is None and self.dialect is None:
            return self.context if self.context else None
        return handler(self)


EnvExceptionInput = str | dict[str, Any] | IndexContext | None

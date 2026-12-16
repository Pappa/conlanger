"""Post-split extraction of structured ``IndexContext.position`` (ticket 143)."""

from __future__ import annotations

from typing import Any

from conlanger.ingest.models.index_models import IndexContext, IndexRule
from conlanger.utils.prose_env import extract_position_from_context


def apply_position_extraction_to_context(ctx: IndexContext) -> IndexContext | None:
    """Merge extracted ``position`` keys into ``ctx`` and trim ``context``."""
    remainder, extracted = extract_position_from_context(ctx.context or "")
    if not extracted and remainder == (ctx.context or ""):
        return ctx

    position: dict[str, Any] = dict(ctx.position or {})
    position.update(extracted)
    new_context = remainder if remainder else None

    if not new_context and not position and ctx.dialect is None:
        return None
    if not position:
        position = None
    return IndexContext(context=new_context, position=position, dialect=ctx.dialect)


def apply_index_context_position_extraction(rule: IndexRule) -> IndexRule:
    """Extract ``adjacent_to``, ``near``, and ``medial`` onto env / exception contexts."""
    if rule.env is not None:
        rule.env = apply_position_extraction_to_context(rule.env)
    if rule.exception is not None:
        rule.exception = apply_position_extraction_to_context(rule.exception)
    return rule


__all__ = [
    "apply_index_context_position_extraction",
    "apply_position_extraction_to_context",
    "extract_position_from_context",
]

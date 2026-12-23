"""Structured rule rendering (typed rules → Index-shaped strings for compile)."""

from conlanger.structured.render.legacy_strings import (
    Tier1RenderError,
    render_legacy_index_rule,
    render_legacy_rule_fields,
    structured_index_to_legacy_document,
)

__all__ = [
    "Tier1RenderError",
    "render_legacy_index_rule",
    "render_legacy_rule_fields",
    "structured_index_to_legacy_document",
]

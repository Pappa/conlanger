"""Index rule rendering (typed rules → Index-shaped strings for compile)."""

from conlanger.parse.render.strings import (
    UnsupportedSegmentError,
    render_index_document,
    render_index_rule,
    render_rule_fields,
)

__all__ = [
    "UnsupportedSegmentError",
    "render_index_document",
    "render_index_rule",
    "render_rule_fields",
]

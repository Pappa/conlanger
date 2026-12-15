"""HTML source walk and overlay passes for structured parse."""

from conlanger.structured.parse.html_source import (
    parse_html_tree,
    write_structured_parse_diagnostics,
)
from conlanger.structured.parse.models import HtmlParseResult

__all__ = [
    "HtmlParseResult",
    "parse_html_tree",
    "write_structured_parse_diagnostics",
]

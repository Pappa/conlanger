"""Parse Index Diachronica into the rule index (typed stages); isolated from compile."""

from conlanger.parse.html_source import parse_html_tree, write_parse_diagnostics
from conlanger.parse.io import (
    dump_index_document,
    dump_index_rule,
    load_index_document,
    load_index_rule,
)
from conlanger.parse.models.document import IndexDocument, IndexSection
from conlanger.parse.models.rule import IndexRule
from conlanger.parse.models.segments import Segment, Seq, Stage
from conlanger.parse.results import HtmlParseResult

__all__ = [
    "HtmlParseResult",
    "IndexDocument",
    "IndexRule",
    "IndexSection",
    "Segment",
    "Seq",
    "Stage",
    "dump_index_document",
    "dump_index_rule",
    "load_index_document",
    "load_index_rule",
    "parse_html_tree",
    "write_parse_diagnostics",
]

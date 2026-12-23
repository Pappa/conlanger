"""Parse Index Diachronica into the rule index (typed stages); isolated from compile."""

from conlanger.parse.html_source import parse_html_tree, write_parse_diagnostics
from conlanger.parse.io import (
    dump_index_rule,
    dump_rule_index,
    load_index_rule,
    load_rule_index,
)
from conlanger.parse.models.document import IndexSection, RuleIndex
from conlanger.parse.models.rule import IndexRule
from conlanger.parse.models.segments import Segment, Seq, Stage
from conlanger.parse.results import HtmlParseResult

__all__ = [
    "HtmlParseResult",
    "IndexRule",
    "IndexSection",
    "RuleIndex",
    "Segment",
    "Seq",
    "Stage",
    "dump_index_rule",
    "dump_rule_index",
    "load_index_rule",
    "load_rule_index",
    "parse_html_tree",
    "write_parse_diagnostics",
]

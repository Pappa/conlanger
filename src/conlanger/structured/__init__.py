"""Structured rule index (typed stages); isolated from ingest and compile."""

from conlanger.structured.io import (
    dump_structured_index,
    dump_structured_rule,
    load_structured_index,
    load_structured_rule,
)
from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import Segment, Seq, Stage

__all__ = [
    "Segment",
    "Seq",
    "Stage",
    "StructuredIndex",
    "StructuredRule",
    "StructuredSection",
    "dump_structured_index",
    "dump_structured_rule",
    "load_structured_index",
    "load_structured_rule",
]

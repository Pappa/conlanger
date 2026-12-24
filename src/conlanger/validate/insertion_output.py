"""Static check for ASCA insertions whose output does not name one segment.

ASCA cannot insert a class letter or a bare feature matrix, but only says so
when a word matches the environment.
"""

from __future__ import annotations

import re

from conlanger.compile.tools.asca.group_mappings import ASCA_GROUPINGS

_INSERTION_RE = re.compile(r"\s*[∅*]\s*>(?P<output>[^/|]*)")
# A ``:[...]`` matrix modifies the element before it; any other ``[`` is bare.
_MODIFIER_MATRIX_RE = re.compile(r":\[[^\]]*\]")


def has_class_output(asca_rule: str) -> bool:
    """True when an insertion inserts a class letter or a bare feature matrix."""
    match = _INSERTION_RE.match(asca_rule)
    if match is None:
        return False
    elements = _MODIFIER_MATRIX_RE.sub("", match["output"])
    return "[" in elements or not ASCA_GROUPINGS.isdisjoint(elements)

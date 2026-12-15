"""Owner overlays on working rule text (``raw`` stays HTML-faithful upstream)."""

from __future__ import annotations

import re

from conlanger.structured.config.models import ManualMapping
from conlanger.structured.parse.models import StructuredManualMappingHit


def section_index_prefixes(section_index: str) -> list[str]:
    parts = [part for part in section_index.split(".") if part]
    return [".".join(parts[:index]) for index in range(1, len(parts) + 1)]


def apply_section_mappings(text: str, section_mappings: dict[str, str]) -> str:
    """Replace section-scoped tokens on the working line."""
    if not text or not section_mappings:
        return text
    ordered = sorted(
        section_mappings.items(), key=lambda pair: len(pair[0]), reverse=True
    )
    working = text
    for from_text, to_text in ordered:
        if from_text and from_text in working:
            working = working.replace(from_text, to_text)
    return working


def apply_manual_mappings(
    text: str,
    mappings: list[ManualMapping],
) -> tuple[str, list[StructuredManualMappingHit]]:
    """Apply ``manual_mappings.yml`` rewrites in definition order."""
    if not text or not mappings:
        return text, []
    working = text
    hits: list[StructuredManualMappingHit] = []
    for row in mappings:
        if row.use_regex and re.search(row.from_text, working) is not None:
            working = re.sub(row.from_text, row.to_text, working, count=row.count)
            hits.append(
                StructuredManualMappingHit(from_text=row.from_text, to_text=row.to_text)
            )
        elif row.from_text and row.from_text in working:
            working = working.replace(row.from_text, row.to_text, row.count)
            hits.append(
                StructuredManualMappingHit(from_text=row.from_text, to_text=row.to_text)
            )
    return working, hits


def expand_collectives_in_field(
    text: str,
    expansions: list[tuple[str, tuple[str, ...]]],
) -> str:
    """Fan out collective ``Xₓ`` tokens per ``series_expansions``."""
    if not text or not expansions:
        return text
    parts: list[str] = []
    index = 0
    while index < len(text):
        if text[index] == "{":
            close = text.find("}", index)
            if close == -1:
                parts.append(
                    _expand_collectives_outside_braces(text[index:], expansions)
                )
                break
            inner = text[index + 1 : close]
            parts.append(
                "{" + _expand_collectives_inside_braces(inner, expansions) + "}"
            )
            index = close + 1
        else:
            next_brace = text.find("{", index)
            if next_brace == -1:
                parts.append(
                    _expand_collectives_outside_braces(text[index:], expansions)
                )
                break
            parts.append(
                _expand_collectives_outside_braces(text[index:next_brace], expansions)
            )
            index = next_brace
    return "".join(parts)


def apply_series_expansions(
    text: str,
    series_expansions: dict[str, tuple[str, ...]],
) -> str:
    return expand_collectives_in_field(text, list(series_expansions.items()))


def _expand_collectives_inside_braces(
    inner: str,
    expansions: list[tuple[str, tuple[str, ...]]],
) -> str:
    result = inner
    for token, members in expansions:
        if token in result:
            result = result.replace(token, ",".join(members))
    return result


def _expand_collectives_outside_braces(
    segment: str,
    expansions: list[tuple[str, tuple[str, ...]]],
) -> str:
    result = segment
    for token, members in expansions:
        if token in result:
            result = result.replace(token, "{" + ",".join(members) + "}")
    return result

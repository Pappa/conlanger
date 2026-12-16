"""Section- and rule-level skip / catch-all policies for structured HTML parse."""

from __future__ import annotations

import re
from typing import Literal

from conlanger.structured.config.models import ParserConfig
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import LiteralSegment

_CATCH_ALL_ELSE_RE = re.compile(r"else\??", re.IGNORECASE)


def skipped_section_status(
    section_index: str,
    config: ParserConfig,
) -> Literal["skipped"] | None:
    skipped = {row.id: row for row in config.skip_sections}
    if section_index and section_index in skipped:
        return "skipped"
    return None


def skipped_rule_status(
    rule_id: str | None,
    config: ParserConfig,
) -> tuple[Literal["skipped"] | None, str | None]:
    """Return ``(status, comment)`` when ``rule_id`` is listed in ``skip_rules``."""
    if not rule_id:
        return None, None
    skipped = {row.id: row for row in config.skip_rules}
    if rule_id not in skipped:
        return None, None
    reason = skipped[rule_id].reason
    comment = reason if reason else None
    return "skipped", comment


def _is_catch_all_else(rule: StructuredRule) -> bool:
    """True when ``env`` is a bare Index ``else`` / ``else?`` after gloss strip."""
    env = rule.env
    if env is None or env.position or env.dialect or env.bindings:
        return False
    if len(env.patterns) != 1:
        return False
    sequence = env.patterns[0]
    literals = [segment for segment in sequence if isinstance(segment, LiteralSegment)]
    if not sequence or len(literals) != len(sequence):
        return False
    text = "".join(segment.value for segment in literals)
    return _CATCH_ALL_ELSE_RE.fullmatch(text) is not None


def resolve_catch_all_else_rules(rules: list[StructuredRule]) -> list[StructuredRule]:
    """Rewrite complementary ``/ else`` rules using the immediately preceding env.

    When the previous rule in the same section has ``env``, the else rule omits
    ``env`` and copies that environment onto ``exception`` (legacy F1).
    """
    if not rules:
        return rules
    resolved: list[StructuredRule] = []
    for rule in rules:
        current = rule.model_copy(deep=True)
        previous = resolved[-1] if resolved else None
        if (
            _is_catch_all_else(current)
            and previous is not None
            and previous.env is not None
        ):
            current.env = None
            current.exception = previous.env.model_copy(deep=True)
        resolved.append(current)
    return resolved

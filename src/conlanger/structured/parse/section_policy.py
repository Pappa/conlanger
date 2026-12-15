"""Section- and rule-level skip / catch-all policies for structured HTML parse."""

from __future__ import annotations

from typing import Literal

from conlanger.structured.config.models import ParserConfig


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


def resolve_catch_all_else_rules[T](rules: list[T]) -> list[T]:
    """Placeholder pass-through until env parsing exists (task 0066+).

    Legacy ``resolve_catch_all_else_rules`` rewrites complementary ``/ else`` rows
    using the previous rule's ``env``. Structured parse will hook the same policy
    once ``Context`` env fields are populated from the grammar pass.
    """
    return list(rules)

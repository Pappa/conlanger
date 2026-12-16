"""Flatten nested Index ``{}`` sets on legacy rule fields (parse-time P4)."""

from __future__ import annotations

from conlanger.ingest.models.index_models import IndexRule
from conlanger.utils.flatten_nested_sets import flatten_nested_sets

__all__ = [
    "flatten_nested_sets",
    "flatten_nested_sets_in_rule_fields",
    "flatten_nested_sets_in_section_rules",
]


def flatten_nested_sets_in_rule_fields(rule: IndexRule) -> IndexRule:
    """Return a copy of ``rule`` with ``env`` / ``exception`` / ``stages`` flattened."""
    updated = rule.model_copy(deep=True)
    for ctx in updated.contexts:
        if not ctx.context:
            continue
        ctx.context = flatten_nested_sets(ctx.context)
    if updated.stages:
        updated.stages = [
            flatten_nested_sets(stage) if stage else stage for stage in updated.stages
        ]
    return updated


def flatten_nested_sets_in_section_rules(
    rules: list[IndexRule],
) -> list[IndexRule]:
    """Flatten env/exception/stages on each rule (after else resolution)."""
    return [flatten_nested_sets_in_rule_fields(rule) for rule in rules]

"""Apply corpus-level mapping helpers to ``IndexRule`` (stages + env/exception).

Feature and IPA passes normalize ``IndexContext.context`` strings (and ``stages``)
only — not ``position`` keys. In ``IndexDiachronicaParser.parse_rule_string`` they run
**before** ``apply_index_context_position_extraction`` so neighbour targets still in
env prose (e.g. ``near [+emphatic]``) are mapped first; extraction then copies the
normalized material into structured ``position``.
"""

from __future__ import annotations

from conlanger.ingest.models.index_models import IndexRule
from conlanger.ingest.models.mappings import (
    FeatureMapping,
    normalize_feature_matrices_in_field,
    normalize_ipa_in_field,
)
from conlanger.ingest.utils.length_marks import normalize_index_length_marks
from conlanger.ingest.utils.series import expand_collectives_in_field


def apply_series_expansions(
    rule: str,
    series_expansions: dict[str, tuple[str, ...]],
) -> IndexRule:
    """Expand collective subscript tokens on stages and env/exception context."""
    expansions = list(series_expansions.items())
    return expand_collectives_in_field(rule, expansions)


def apply_feature_mappings(
    rule: IndexRule,
    mappings: dict[str, FeatureMapping],
) -> IndexRule:
    """Normalize feature matrices on stages and env/exception ``context``."""
    if not mappings:
        return rule
    rule.stages = [
        normalize_feature_matrices_in_field(stage, mappings) for stage in rule.stages
    ]
    for ctx in rule.contexts:
        if ctx.context:
            ctx.context = normalize_feature_matrices_in_field(ctx.context, mappings)
    return rule


def apply_index_length_marks(rule: IndexRule) -> IndexRule:
    """Rewrite suffix ``ː`` and optional ``(ː)`` to ``+long`` on index fields."""
    rule.stages = [normalize_index_length_marks(stage) for stage in rule.stages]
    for ctx in rule.contexts:
        if ctx.context:
            ctx.context = normalize_index_length_marks(ctx.context)
    return rule


def apply_ipa_mappings(rule: IndexRule, mappings: dict[str, str]) -> IndexRule:
    """Normalize IPA on stages and env/exception ``context``."""
    if not mappings:
        return rule
    rule.stages = [normalize_ipa_in_field(stage, mappings) for stage in rule.stages]
    for ctx in rule.contexts:
        if ctx.context:
            ctx.context = normalize_ipa_in_field(ctx.context, mappings)
    return rule

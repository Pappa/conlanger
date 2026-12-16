"""Parse-time normalization for Index prose position phrases in env fields (ticket 107)."""

from __future__ import annotations

from conlanger.ingest.models.index_models import IndexRule
from conlanger.utils.prose_env import normalize_bare_prose_position_env


def apply_prose_position_env_conditions(rule: IndexRule) -> IndexRule:
    """Normalize bare Index position prose in ``env`` (ticket 107)."""
    env = rule.env.context if rule.env else None
    if not env:
        return rule

    comment_fragments: list[str] = []

    if rule.exception is not None:
        return rule

    normalized, captures, flags = normalize_bare_prose_position_env(env)
    if normalized != env or captures or flags:
        rule.env = normalized
        comment_fragments.extend(captures)
        if flags.get("sporadic"):
            rule.sporadic = True
        rule.merge_comment(*comment_fragments)
    return rule

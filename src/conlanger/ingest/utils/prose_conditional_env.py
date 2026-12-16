"""Parse-time normalization for Index prose conditional env phrases (ticket 134)."""

from __future__ import annotations

from conlanger.ingest.models.index_models import IndexRule
from conlanger.utils.input_stage_matrix import attach_focus_matrix_to_input_stage
from conlanger.utils.prose_env import normalize_prose_conditional_env_field


def apply_prose_conditional_env_conditions(rule: IndexRule) -> IndexRule:
    """Normalize prose conditional env/exception fields (ticket 134)."""
    env = rule.env.context if rule.env else None
    if env:
        normalized, captures, flags, input_matrix = (
            normalize_prose_conditional_env_field(env)
        )
        comment_fragments = list(captures)
        if normalized != env or comment_fragments or flags or input_matrix:
            rule.env = normalized if normalized else None
            if input_matrix and rule.stages:
                merged = attach_focus_matrix_to_input_stage(rule.stages, input_matrix)
                if merged is not None:
                    rule.stages = merged
            if flags.get("sporadic"):
                rule.sporadic = True
            rule.merge_comment(*comment_fragments)

    exception = rule.exception.context if rule.exception else None
    if exception:
        exc_norm, exc_caps, exc_flags, _ = normalize_prose_conditional_env_field(
            exception
        )
        if exc_norm != exception or exc_caps or exc_flags:
            rule.exception = exc_norm if exc_norm else None
            if exc_flags.get("sporadic"):
                rule.sporadic = True
            rule.merge_comment(*exc_caps)

    return rule

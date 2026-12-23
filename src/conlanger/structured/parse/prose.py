"""Tier-3 prose on a working rule line: gloss, position, dialect, sporadic.

The phonological remainder is handed to the surface grammar. Position targets
and dialect stay on ``Context``. An environment or exception the grammar cannot
parse is cleared into ``comment`` and reported as ``env_fallback``.
"""

from __future__ import annotations

import re

from pydantic import Field

from conlanger.structured.models.contexts import DialectValue, PositionValue
from conlanger.structured.models.segments import Segment, Seq
from conlanger.structured.parse.grammar import (
    RuleSurfaceParseError,
    parse_rule_surface,
    split_semicolon_comment,
)
from conlanger.utils.gloss import (
    apply_dialects_to_context,
    comment_has_uncertainty_qualifier,
    extract_field_wrapped_quoted_gloss_from_field,
    extract_trailing_gloss_from_field,
    extract_uncertainty_qualifier_from_field,
    field_has_uncertainty_qualifier,
)
from conlanger.utils.input_stage_matrix import attach_focus_matrix_to_input_stage
from conlanger.utils.models import FrozenStrictModel
from conlanger.utils.parsing import (
    _strip_leading_index_list_marker,
    split_input_output,
    split_post_arrow,
)
from conlanger.utils.prose_env import (
    extract_position_from_context,
    normalize_bare_prose_position_env,
    normalize_prose_conditional_env_field,
    penult_position,
)
from conlanger.utils.syllable_position import (
    strip_editorial_in_before_syllable_position,
)
from conlanger.utils.transform_fields import normalize_stress_conditions

_DOUBLE_SLASH = " // "

# Prose env heads and exception tails the lenient grammar would read as
# segments (legacy parity, 0071).
_MAYBE_ENV_RE = re.compile(r"^maybe\??$", re.IGNORECASE)
_ODD_SYLLABLES_ENV_RE = re.compile(r"^(?:in\s+)?odd\s+syllables?$", re.IGNORECASE)
_VOID_ENV = "∅"
_DIALECT_NAME_RE = re.compile(r"^[A-Z][a-zA-Z]+$")
_SHORT_ONLY_TAIL_RE = re.compile(r"^(_[^,]+),\s*short\s+only\)$", re.IGNORECASE)


class ProseAdjustment(FrozenStrictModel):
    """Prose facts plus a grammar-ready working line."""

    working_line: str
    comment: str | None = None
    sporadic: bool | None = None
    env_position: dict[str, PositionValue] | None = None
    env_dialect: DialectValue | None = None
    exception_position: dict[str, PositionValue] | None = None
    exception_dialect: DialectValue | None = None
    env_fallback: str | None = None


def prepare_prose(working_line: str) -> ProseAdjustment:
    """Strip Index prose from ``working_line`` and record structured leftovers."""
    stripped = _strip_leading_index_list_marker(working_line)
    head, semicolon_comment = split_semicolon_comment(stripped)
    comments: list[str] = []
    if semicolon_comment:
        comments.append(semicolon_comment)
    sporadic = bool(
        semicolon_comment and comment_has_uncertainty_qualifier(semicolon_comment)
    )

    split = split_input_output(head)
    if split is None:
        return ProseAdjustment(
            working_line=head,
            comment=_join_comment(*comments),
            sporadic=True if sporadic else None,
        )

    left, post_arrow = split
    out, env, exception = split_post_arrow(post_arrow)
    stages = _spine_stages(left, out)
    original_stages = list(stages)
    original_env = env
    original_exception = exception

    cleaned_stages: list[str] = []
    for stage in stages:
        cleaned, stage_comments, stage_sporadic = _clean_stage(stage)
        cleaned_stages.append(cleaned)
        comments.extend(stage_comments)
        sporadic = sporadic or stage_sporadic
    stages = cleaned_stages

    env, env_comments, env_sporadic = _clean_context(env)
    exception, exc_comments, exc_sporadic = _clean_context(exception)
    comments.extend(env_comments)
    comments.extend(exc_comments)
    sporadic = sporadic or env_sporadic or exc_sporadic

    if env and _DOUBLE_SLASH in env:
        slash_head, slash_tail = env.split(_DOUBLE_SLASH, 1)
        env = slash_head.strip() or None
        tail = slash_tail.strip()
        if tail:
            if exception:
                comments.append(tail)
            else:
                exception = tail

    env, head_comments, head_sporadic = _prose_env_head(env)
    exception, tail_comments = _prose_exception_tail(exception)
    comments.extend(head_comments)
    comments.extend(tail_comments)
    sporadic = sporadic or head_sporadic

    env_field = _prose_field(env, bare_position=exception is None)
    exc_field = _prose_field(exception, bare_position=True, is_exception=True)
    comments.extend(env_field.comments)
    comments.extend(exc_field.comments)
    sporadic = sporadic or env_field.sporadic or exc_field.sporadic
    stages = _apply_matrices(stages, env_field.matrices or exc_field.matrices)

    env = env_field.text
    exception = exc_field.text
    env_position = env_field.position
    env_dialect = env_field.dialect
    exception_position = exc_field.position
    exception_dialect = exc_field.dialect

    cleared: list[str] = []
    env, env_tail = _strip_unclosed_paren_tail(env)
    exception, exception_tail = _strip_unclosed_paren_tail(exception)
    comments.extend(env_tail)
    comments.extend(exception_tail)
    if env and not _field_parses(env):
        comments.append(env)
        cleared.append(f"env:{env}")
        env = None
    if exception and not _field_parses(exception):
        comments.append(exception)
        cleared.append(f"exception:{exception}")
        exception = None

    prose_changed = (
        stages != original_stages
        or env != original_env
        or exception != original_exception
        or env_position is not None
        or env_dialect is not None
        or exception_position is not None
        or exception_dialect is not None
        or bool(cleared)
    )
    working = _reassemble(stages, env, exception) if prose_changed else head
    return ProseAdjustment(
        working_line=working,
        comment=_join_comment(*comments),
        sporadic=True if sporadic else None,
        env_position=env_position,
        env_dialect=env_dialect,
        exception_position=exception_position,
        exception_dialect=exception_dialect,
        env_fallback="; ".join(cleared) if cleared else None,
    )


_UNCLOSED_PAREN_TAIL_RE = re.compile(r"^(?P<head>.*?)\s*\((?P<tail>[^()]*)$")


def _strip_unclosed_paren_tail(text: str | None) -> tuple[str | None, list[str]]:
    """Drop a dangling ``(gloss`` tail left when ``;`` split a parenthetical.

    Only applies when the remaining head parses as a context; otherwise the
    field is returned unchanged and the caller clears it.
    """
    if not text or _field_parses(text):
        return text, []
    match = _UNCLOSED_PAREN_TAIL_RE.match(text)
    if match is None:
        return text, []
    head = match.group("head").strip()
    if not head or not _field_parses(head):
        return text, []
    tail = match.group("tail").strip()
    return head, [tail] if tail else []


def _prose_env_head(text: str | None) -> tuple[str | None, list[str], bool]:
    """Bare focus for ``maybe`` / ``odd syllables``; drop a void ``∅`` env."""
    if not text:
        return text, [], False
    if _MAYBE_ENV_RE.match(text):
        return "_", ["maybe"], True
    if _ODD_SYLLABLES_ENV_RE.match(text):
        return "_", [text], False
    if text == _VOID_ENV:
        return None, [], False
    return text, [], False


def _prose_exception_tail(text: str | None) -> tuple[str | None, list[str]]:
    """Move a dialect name or ``, short only)`` tail into comment."""
    if not text:
        return text, []
    if _DIALECT_NAME_RE.match(text):
        return None, [text]
    match = _SHORT_ONLY_TAIL_RE.match(text)
    if match:
        return match.group(1), ["short only"]
    return text, []


class _FieldProse(FrozenStrictModel):
    """One environment or exception field after prose extraction."""

    text: str | None = None
    position: dict[str, PositionValue] | None = None
    dialect: DialectValue | None = None
    comments: list[str] = Field(default_factory=list)
    sporadic: bool = False
    matrices: list[str] = Field(default_factory=list)


def _prose_field(
    text: str | None, *, bare_position: bool, is_exception: bool = False
) -> _FieldProse:
    if not text:
        return _FieldProse()
    comments: list[str] = []
    sporadic = False
    matrices: list[str] = []

    rewritten, stress_caps, stress_matrix = normalize_stress_conditions(text)
    comments.extend(stress_caps)
    if stress_matrix:
        matrices.append(stress_matrix)
    text = _blank(rewritten)

    if text:
        rewritten, cond_caps, flags, cond_matrix = (
            normalize_prose_conditional_env_field(text)
        )
        comments.extend(cond_caps)
        sporadic = sporadic or bool(flags.get("sporadic"))
        # A bare exception matrix stays the exception; it is not the input's
        # condition (legacy parity, 0076).
        if cond_matrix and not is_exception:
            matrices.append(cond_matrix)
        text = _blank(rewritten)

    if text and bare_position:
        rewritten, bare_caps, flags = normalize_bare_prose_position_env(text)
        comments.extend(bare_caps)
        sporadic = sporadic or bool(flags.get("sporadic"))
        text = _blank(rewritten)

    position: dict[str, PositionValue] | None = None
    if text:
        remainder, penult, penult_caps = penult_position(text)
        if penult:
            comments.extend(penult_caps)
            return _FieldProse(
                text=None,
                position=dict(penult),
                comments=comments,
                sporadic=sporadic,
                matrices=matrices,
            )
        text = _blank(remainder)

    if text:
        text = _blank(strip_editorial_in_before_syllable_position(text))

    if text:
        remainder, extracted = extract_position_from_context(text)
        typed = _typed_position(extracted)
        if typed is not None:
            position = typed
            text = _blank(remainder)

    dialect: DialectValue | None = None
    if text:
        text, dialect = _dialect_from_text(text)
        text = _blank(text)

    return _FieldProse(
        text=text,
        position=position,
        dialect=dialect,
        comments=comments,
        sporadic=sporadic,
        matrices=matrices,
    )


def _typed_position(
    extracted: dict[str, bool | str],
) -> dict[str, PositionValue] | None:
    if not extracted:
        return None
    typed: dict[str, PositionValue] = {}
    for key, value in extracted.items():
        if isinstance(value, bool):
            typed[key] = value
            continue
        sequence = _parse_target(value)
        if sequence is None:
            return None
        typed[key] = [sequence]
    return typed


def _parse_target(text: str) -> Seq | None:
    try:
        parsed = parse_rule_surface(f"∅ → ∅ / {text}")
    except RuleSurfaceParseError:
        return None
    if parsed.env is None or len(parsed.env.patterns) != 1:
        return None
    return parsed.env.patterns[0]


def _dialect_from_text(
    text: str,
) -> tuple[str | None, DialectValue | None]:
    result = apply_dialects_to_context(text)
    if isinstance(result, str):
        return _blank(result), None
    dialect = result.get("dialect")
    context = result.get("context")
    if not isinstance(dialect, (bool, str, list)):
        dialect = None
    if isinstance(context, str):
        return _blank(context), dialect
    return None, dialect


def _clean_stage(original: str) -> tuple[str, list[str], bool]:
    sporadic = field_has_uncertainty_qualifier(original)
    value, captures = extract_uncertainty_qualifier_from_field(original)
    if not value:
        return "", captures, sporadic
    wrapped, wrapped_caps = extract_field_wrapped_quoted_gloss_from_field(value)
    if wrapped_caps:
        return wrapped, [*captures, *wrapped_caps], sporadic
    glossed, gloss_caps = extract_trailing_gloss_from_field(value)
    if not glossed:
        glossed = value
    return glossed, [*captures, *gloss_caps], sporadic


def _clean_context(
    original: str | None,
) -> tuple[str | None, list[str], bool]:
    if not original:
        return None, [], False
    sporadic = field_has_uncertainty_qualifier(original)
    value, captures = extract_uncertainty_qualifier_from_field(original)
    if not value:
        return None, captures, sporadic
    wrapped, wrapped_caps = extract_field_wrapped_quoted_gloss_from_field(value)
    if wrapped_caps:
        return _blank(wrapped), [*captures, *wrapped_caps], sporadic
    glossed, gloss_caps = extract_trailing_gloss_from_field(
        value, include_unclosed_paren=False
    )
    return _blank(glossed), [*captures, *gloss_caps], sporadic


def _apply_matrices(stages: list[str], matrices: list[str]) -> list[str]:
    current = stages
    for matrix in matrices:
        merged = attach_focus_matrix_to_input_stage(current, matrix)
        if merged is not None:
            current = merged
    return current


def _field_parses(text: str) -> bool:
    try:
        parse_rule_surface(f"∅ → ∅ / {text}")
    except RuleSurfaceParseError:
        return False
    return True


def _spine_stages(left: str, out: str) -> list[str]:
    stages = [left.strip()] if left.strip() else []
    if not out:
        return stages
    if "→" in out:
        stages.extend(part.strip() for part in out.split("→") if part.strip())
    elif out.strip():
        stages.append(out.strip())
    return stages


def _reassemble(stages: list[str], env: str | None, exception: str | None) -> str:
    spine = " → ".join(stages)
    if env and exception:
        return f"{spine} / {env} ! {exception}"
    if env:
        return f"{spine} / {env}"
    if exception:
        return f"{spine} / !{exception}"
    return spine


def _blank(text: str | None) -> str | None:
    if text is None:
        return None
    stripped = text.strip()
    return stripped or None


def _join_comment(*fragments: str | None) -> str | None:
    parts = [
        fragment.strip() for fragment in fragments if fragment and fragment.strip()
    ]
    if not parts:
        return None
    return "; ".join(parts)


_rebuild_types = {
    "DialectValue": DialectValue,
    "PositionValue": PositionValue,
    "Segment": Segment,
    "Seq": Seq,
}
_FieldProse.model_rebuild(_types_namespace=_rebuild_types)
ProseAdjustment.model_rebuild(_types_namespace=_rebuild_types)

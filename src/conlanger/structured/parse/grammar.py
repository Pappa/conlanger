"""Recursive-descent parser for Index rule surface syntax (typed stages)."""

from __future__ import annotations

from conlanger.structured.models.contexts import Binding, Context
from conlanger.structured.models.segments import (
    SUBSCRIPT_BY_MARK,
    BoundarySegment,
    ClassSegment,
    Feature,
    FocusSegment,
    GapSegment,
    LiteralSegment,
    MatrixSegment,
    Modifier,
    NullSegment,
    OptionalSegment,
    Segment,
    Seq,
    SetSegment,
    Stage,
    Subscript,
    VariationSegment,
)
from conlanger.structured.parse.lexer import (
    CharKind,
    char_kind,
    consumes_literal_grapheme,
    is_modifier_only_optional,
)
from conlanger.utils.bracket_scanner import BRACES, PARENS, split_outside_brackets
from conlanger.utils.models import FrozenStrictModel
from conlanger.utils.parsing import (
    _strip_leading_index_list_marker,
    split_input_output,
    split_post_arrow,
)

_STRESS = "\u201d"
_ELLIPSIS = "…"


class RuleSurfaceParseError(Exception):
    """Raised when surface syntax cannot be parsed into typed segments."""


class ParsedRuleSurface(FrozenStrictModel):
    stages: list[Stage]
    env: Context | None = None
    exception: Context | None = None


def _boundary_segment(char: str) -> BoundarySegment:
    if char == "#":
        return BoundarySegment(mark="word")
    if char == "$":
        return BoundarySegment(mark="stem")
    return BoundarySegment(mark="syllable")


def _feature_from_token(token: str) -> Feature:
    if token[:1] in "+-":
        rest = token[1:]
        if rest[:1].isspace():
            return Feature(name=rest.strip(), value=f"{token[0]} ")
        return Feature(name=rest.strip(), value=token[0])
    if ":" in token:
        name, value = token.split(":", 1)
        return Feature(name=name.strip(), value=value.strip())
    return Feature(name=token.strip(), value="")


def _read_matrix(
    text: str, index: int, *, allow_empty: bool = False
) -> tuple[list[Feature], str, int]:
    close = text.find("]", index)
    if close < 0:
        raise RuleSurfaceParseError("unclosed feature matrix")
    inner = text[index + 1 : close]
    parts = [
        part.strip()
        for part in split_outside_brackets(
            inner, ",", flush_on_separator="always", strip_parts=True
        )
        if part.strip()
    ]
    if not parts and not allow_empty:
        raise RuleSurfaceParseError("empty feature matrix")
    return [_feature_from_token(part) for part in parts], inner, close + 1


def _read_subscript(
    text: str, index: int, *, host_is_class: bool
) -> tuple[Subscript, int]:
    kind, value = SUBSCRIPT_BY_MARK[text[index]]
    if kind == "digit":
        kind = "slot" if host_is_class else "series"
    return Subscript(kind=kind, index=value), index + 1  # type: ignore[arg-type]


def _attach_matrix(segment: Segment, features: list[Feature], inner: str) -> bool:
    if isinstance(segment, (LiteralSegment, ClassSegment, MatrixSegment)):
        segment.features = features
        segment.matrix_text = inner
        return True
    return False


def _try_attach_optional_modifier(
    segment: Segment, text: str, index: int
) -> int | None:
    if index >= len(text) or text[index] != "(":
        return None
    close = PARENS.closing_index(text, index)
    if close is None:
        raise RuleSurfaceParseError("unclosed optional modifier")
    inner = text[index + 1 : close]
    if not is_modifier_only_optional(inner):
        return None
    modifier = Modifier(value=inner.strip(), optional=True)
    if isinstance(segment, (LiteralSegment, ClassSegment, SetSegment)):
        segment.modifiers.append(modifier)
        return close + 1
    return None


def _consume_postfixes(segment: Segment, text: str, index: int) -> int:
    while index < len(text):
        if (
            text[index] in SUBSCRIPT_BY_MARK
            and isinstance(segment, (LiteralSegment, ClassSegment))
            and segment.subscript is None
        ):
            subscript, index = _read_subscript(
                text, index, host_is_class=isinstance(segment, ClassSegment)
            )
            segment.subscript = subscript
            continue
        if text.startswith(":[", index) and getattr(segment, "features", None) is None:
            features, inner, next_index = _read_matrix(text, index + 1)
            if _attach_matrix(segment, features, inner):
                if isinstance(segment, (LiteralSegment, ClassSegment)):
                    segment.matrix_colon = True
                index = next_index
                continue
            break
        if (
            text[index] == _STRESS
            and isinstance(segment, (LiteralSegment, ClassSegment))
            and index + 1 < len(text)
            and text[index + 1] in "_("
        ):
            segment.stressed = True
            index += 1
            continue
        if (
            text[index] == "["
            and not text.startswith("[]", index)
            and getattr(segment, "features", None) is None
        ):
            features, inner, next_index = _read_matrix(text, index)
            if _attach_matrix(segment, features, inner):
                index = next_index
                continue
            break
        attached = _try_attach_optional_modifier(segment, text, index)
        if attached is not None:
            index = attached
            continue
        break
    return index


def _apply_stress(segment: Segment) -> None:
    if isinstance(segment, (LiteralSegment, ClassSegment)):
        segment.stressed = True
        return
    if isinstance(segment, SetSegment):
        for member in segment.members:
            for item in member:
                _apply_stress(item)
        return
    if isinstance(segment, OptionalSegment):
        for item in segment.items:
            _apply_stress(item)
        return
    if isinstance(segment, VariationSegment):
        for alternative in segment.alternatives:
            for item in alternative:
                _apply_stress(item)


def _parse_gap_optional(inner: str) -> Segment:
    if inner.startswith(_ELLIPSIS):
        rest = inner[len(_ELLIPSIS) :].strip()
    else:
        rest = inner[3:].strip()
    if not rest:
        return GapSegment()
    repeated = _parse_seq(rest)
    if len(repeated) == 1:
        return GapSegment(repeat_of=repeated[0])
    return OptionalSegment(items=[GapSegment(), *repeated])


def _parse_core(text: str, index: int) -> tuple[Segment, int]:
    kind = char_kind(text, index)
    if kind == CharKind.END:
        raise RuleSurfaceParseError("unexpected end of input")
    if text[index] == "[":
        # ``[]`` is the Index wildcard; stage parsing rejects it (``_parse_stage``).
        features, inner, next_index = _read_matrix(text, index, allow_empty=True)
        return MatrixSegment(features=features, matrix_text=inner), next_index
    if text.startswith(_ELLIPSIS, index):
        return GapSegment(), index + len(_ELLIPSIS)
    if text.startswith("...", index):
        return GapSegment(), index + 3
    if kind == CharKind.BOUNDARY:
        return _boundary_segment(text[index]), index + 1
    if kind == CharKind.FOCUS:
        return FocusSegment(), index + 1
    if kind == CharKind.NULL:
        return NullSegment(), index + 1
    if kind == CharKind.CLASS:
        return ClassSegment(value=text[index]), index + 1
    if kind == CharKind.SET_OPEN:
        close = BRACES.closing_index(text, index)
        if close is None:
            raise RuleSurfaceParseError("unclosed set")
        inner = text[index + 1 : close]
        members = [
            _parse_seq(member)
            for member in split_outside_brackets(
                inner, ",", flush_on_separator="always", strip_parts=True
            )
        ]
        return SetSegment(members=members), close + 1
    if kind == CharKind.OPT_OPEN:
        close = PARENS.closing_index(text, index)
        if close is None:
            raise RuleSurfaceParseError("unclosed optional group")
        inner = text[index + 1 : close]
        if is_modifier_only_optional(inner):
            raise RuleSurfaceParseError("bare modifier optional needs a host literal")
        if inner.startswith((_ELLIPSIS, "...")):
            return _parse_gap_optional(inner), close + 1
        return OptionalSegment(items=_parse_seq(inner)), close + 1
    end = consumes_literal_grapheme(text, index)
    if end == index:
        raise RuleSurfaceParseError(f"cannot parse literal at {text[index:]!r}")
    return LiteralSegment(value=text[index:end]), end


def _parse_atom(text: str, index: int) -> tuple[Segment, int]:
    stressed = False
    if text[index] == _STRESS:
        stressed = True
        index += 1
        if index >= len(text):
            raise RuleSurfaceParseError("stress mark without a host")
    segment, index = _parse_core(text, index)
    if stressed:
        _apply_stress(segment)
    return segment, index


def _parse_atoms(text: str) -> Seq:
    segments: list[Segment] = []
    index = 0
    length = len(text)
    while index < length:
        if text[index].isspace():
            if segments and not (
                isinstance(segments[-1], LiteralSegment) and segments[-1].value == " "
            ):
                segments.append(LiteralSegment(value=" "))
            while index < length and text[index].isspace():
                index += 1
            continue
        if text[index] == _STRESS and (
            index + 1 >= length or text[index + 1].isspace()
        ):
            if not segments:
                raise RuleSurfaceParseError("stress mark without a host")
            segments.append(LiteralSegment(value=_STRESS))
            index += 1
            continue
        segment, index = _parse_atom(text, index)
        index = _consume_postfixes(segment, text, index)
        # Index ``*”V`` is stressed V. ``*”{…}`` keeps the star.
        if (
            isinstance(segment, LiteralSegment)
            and segment.value == "*"
            and not segment.modifiers
            and segment.subscript is None
            and not segment.stressed
            and index < length
            and text[index] == _STRESS
            and (index + 1 >= length or text[index + 1] != "{")
        ):
            continue
        segments.append(segment)
    if not segments:
        raise RuleSurfaceParseError("empty sequence")
    return segments


def _parse_seq(text: str) -> Seq:
    trimmed = text.strip()
    if not trimmed:
        return []
    if "~" in trimmed:
        pieces = split_outside_brackets(trimmed, "~", strip_parts=True)
        if len(pieces) > 1:
            return [
                VariationSegment(alternatives=[_parse_seq(piece) for piece in pieces])
            ]
    return _parse_atoms(trimmed)


def _parse_stage_field(text: str) -> Seq:
    return _parse_seq(text)


def _parse_stage(text: str) -> Stage:
    trimmed = text.strip()
    if not trimmed:
        raise RuleSurfaceParseError("empty stage")
    slots = [
        _parse_stage_field(slot)
        for slot in split_outside_brackets(trimmed, " ", strip_parts=True)
        if slot.strip()
    ]
    if not slots:
        raise RuleSurfaceParseError("stage has no slots")
    if any(
        isinstance(segment, MatrixSegment) and not segment.features
        for slot in slots
        for segment in slot
    ):
        raise RuleSurfaceParseError("empty feature matrix")
    return Stage(slots=slots)


def _try_parse_binding(text: str) -> Binding | None:
    if "=" not in text or " or " in text.lower() or " and " in text.lower():
        return None
    host_text, rhs_text = text.split("=", 1)
    host_text, rhs_text = host_text.strip(), rhs_text.strip()
    if not host_text or not rhs_text or "=" in rhs_text:
        return None
    try:
        host_seq = _parse_seq(host_text)
        rhs_seq = _parse_seq(rhs_text)
    except RuleSurfaceParseError:
        return None
    if len(host_seq) != 1 or not rhs_seq:
        return None
    return Binding(host=host_seq[0], equals=[rhs_seq])


def _context_from_field(text: str | None) -> Context | None:
    if text is None or not text.strip():
        return None
    stripped = text.strip()
    binding = _try_parse_binding(stripped)
    if binding is not None:
        return Context(bindings=[binding])
    return Context(patterns=[_parse_seq(stripped)])


def split_semicolon_comment(text: str) -> tuple[str, str | None]:
    head, _, tail = text.partition(";")
    return head.rstrip(), tail.strip() or None


def parse_rule_surface(working: str) -> ParsedRuleSurface:
    """Parse overlay-adjusted working text into stages and env/exception contexts."""
    working = _strip_leading_index_list_marker(working)
    working, _comment = split_semicolon_comment(working)
    split = split_input_output(working)
    if split is None:
        msg = "rule spine missing arrow"
        raise RuleSurfaceParseError(msg)
    left, post_arrow = split
    out, env_text, exception_text = split_post_arrow(post_arrow)
    spine_strings: list[str] = [left.strip()]
    if out:
        if "→" in out:
            spine_strings.extend(
                segment.strip() for segment in out.split("→") if segment.strip()
            )
        else:
            spine_strings.append(out.strip())
    spine_strings = [part for part in spine_strings if part]
    if not spine_strings:
        raise RuleSurfaceParseError("empty spine")
    stages = [_parse_stage(part) for part in spine_strings]
    env = _context_from_field(env_text)
    exception = _context_from_field(exception_text)
    return ParsedRuleSurface(stages=stages, env=env, exception=exception)

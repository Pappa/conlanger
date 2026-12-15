"""Recursive-descent parser for Index rule surface syntax (typed stages)."""

from __future__ import annotations

from conlanger.structured.models.contexts import Context
from conlanger.structured.models.segments import (
    BoundarySegment,
    ClassSegment,
    FocusSegment,
    LiteralSegment,
    Modifier,
    NullSegment,
    OptionalSegment,
    Segment,
    Seq,
    SetSegment,
    Stage,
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


def _parse_atom(text: str, index: int) -> tuple[Segment, int]:
    kind = char_kind(text, index)
    if kind == CharKind.END:
        raise RuleSurfaceParseError("unexpected end of input")
    if kind == CharKind.BOUNDARY:
        seg = _boundary_segment(text[index])
        return seg, index + 1
    if kind == CharKind.FOCUS:
        return FocusSegment(), index + 1
    if kind == CharKind.NULL:
        return NullSegment(), index + 1
    if kind == CharKind.CLASS:
        letter = text[index]
        return ClassSegment(value=letter), index + 1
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
        items = _parse_seq(inner)
        return OptionalSegment(items=items), close + 1
    end = consumes_literal_grapheme(text, index)
    if end == index:
        raise RuleSurfaceParseError(f"cannot parse literal at {text[index:]!r}")
    value = text[index:end]
    next_index = end
    modifiers: list[Modifier] = []
    while next_index < len(text) and text[next_index] == "(":
        pclose = PARENS.closing_index(text, next_index)
        if pclose is None:
            raise RuleSurfaceParseError("unclosed optional modifier")
        inner = text[next_index + 1 : pclose]
        if is_modifier_only_optional(inner):
            modifiers.append(
                Modifier(value=inner.strip(), optional=True),
            )
            next_index = pclose + 1
            continue
        break
    if modifiers:
        return LiteralSegment(value=value, modifiers=modifiers), next_index
    return LiteralSegment(value=value), next_index


def _parse_seq(text: str) -> Seq:
    trimmed = text.strip()
    if not trimmed:
        return []
    segments: list[Segment] = []
    index = 0
    length = len(trimmed)
    while index < length:
        while index < length and trimmed[index].isspace():
            index += 1
        if index >= length:
            break
        segment, index = _parse_atom(trimmed, index)
        segments.append(segment)
    if not segments:
        raise RuleSurfaceParseError("empty sequence")
    return segments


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
    return Stage(slots=slots)


def _context_from_field(text: str | None) -> Context | None:
    if text is None or not text.strip():
        return None
    pattern = _parse_seq(text.strip())
    return Context(patterns=[pattern])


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

"""Assemble ``StructuredRule`` rows from HTML overlays and surface-syntax parse."""

from __future__ import annotations

from conlanger.structured.models.contexts import Context, DialectValue, PositionValue
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    ClassSegment,
    GapSegment,
    LiteralSegment,
    OptionalSegment,
    Segment,
    SetSegment,
    Stage,
    VariationSegment,
)
from conlanger.structured.parse.grammar import (
    RuleSurfaceParseError,
    parse_rule_surface,
)
from conlanger.structured.parse.prose import prepare_prose
from conlanger.utils.models import StrictModel


class StructuredRuleBuildResult(StrictModel):
    rule: StructuredRule
    parsed: bool
    skip_reason: str | None = None
    env_fallback: str | None = None


def is_surface_parseable(working_line: str) -> tuple[bool, str | None]:
    if _nested_brace_check(working_line):
        return False, "unbalanced_braces"
    return True, None


def _nested_brace_check(text: str) -> bool:
    depth = 0
    for char in text:
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        if depth < 0:
            return True
    return depth != 0


def normalize_ipa_text(text: str, mappings: dict[str, str]) -> str:
    if not text or not mappings:
        return text
    for source in sorted(mappings.keys(), key=len, reverse=True):
        text = text.replace(source, mappings[source])
    return text


def _apply_ipa_to_segment(segment: Segment, mappings: dict[str, str]) -> Segment:
    if isinstance(segment, LiteralSegment):
        segment.value = normalize_ipa_text(segment.value, mappings)
        for modifier in segment.modifiers:
            modifier.value = normalize_ipa_text(modifier.value, mappings)
        return segment
    if isinstance(segment, ClassSegment):
        segment.value = normalize_ipa_text(segment.value, mappings)
        return segment
    if isinstance(segment, SetSegment):
        for member in segment.members:
            for index, inner in enumerate(member):
                member[index] = _apply_ipa_to_segment(inner, mappings)
        for modifier in segment.modifiers:
            modifier.value = normalize_ipa_text(modifier.value, mappings)
        return segment
    if isinstance(segment, OptionalSegment):
        for index, inner in enumerate(segment.items):
            segment.items[index] = _apply_ipa_to_segment(inner, mappings)
        return segment
    if isinstance(segment, VariationSegment):
        for alternative in segment.alternatives:
            for index, inner in enumerate(alternative):
                alternative[index] = _apply_ipa_to_segment(inner, mappings)
        return segment
    if isinstance(segment, GapSegment) and segment.repeat_of is not None:
        segment.repeat_of = _apply_ipa_to_segment(segment.repeat_of, mappings)
    return segment


def apply_ipa_mappings_to_stages(stages: list[Stage], mappings: dict[str, str]) -> None:
    if not mappings:
        return
    for stage in stages:
        for slot in stage.slots:
            for index, segment in enumerate(slot):
                slot[index] = _apply_ipa_to_segment(segment, mappings)


def apply_ipa_mappings_to_context(
    context: Context | None, mappings: dict[str, str]
) -> None:
    if context is None or not mappings:
        return
    for pattern in context.patterns:
        for index, segment in enumerate(pattern):
            pattern[index] = _apply_ipa_to_segment(segment, mappings)
    for binding in context.bindings:
        binding.host = _apply_ipa_to_segment(binding.host, mappings)
        for equals in binding.equals:
            for index, segment in enumerate(equals):
                equals[index] = _apply_ipa_to_segment(segment, mappings)
    if context.position is None:
        return
    rewritten: dict[str, PositionValue] = {}
    for key, value in context.position.items():
        if isinstance(value, bool):
            rewritten[key] = value
            continue
        rewritten[key] = [
            [_apply_ipa_to_segment(segment, mappings) for segment in sequence]
            for sequence in value
        ]
    context.position = rewritten


def _with_prose(
    context: Context | None,
    position: dict[str, PositionValue] | None,
    dialect: DialectValue | None,
) -> Context | None:
    if position is None and dialect is None:
        return context
    if context is None:
        context = Context()
    if position is not None:
        context.position = position
    if dialect is not None:
        context.dialect = dialect
    return context


def build_structured_rule_from_surface(
    *,
    rule_id: str,
    source: str,
    raw: str,
    working_line: str,
    ipa_mappings: dict[str, str],
) -> StructuredRuleBuildResult:
    if _nested_brace_check(working_line):
        return StructuredRuleBuildResult(
            rule=StructuredRule(rule_id=rule_id, source=source, raw=raw),
            parsed=False,
            skip_reason="unbalanced_braces",
        )
    adjustment = prepare_prose(working_line)
    try:
        parsed = parse_rule_surface(adjustment.working_line)
    except RuleSurfaceParseError as exc:
        return StructuredRuleBuildResult(
            rule=StructuredRule(rule_id=rule_id, source=source, raw=raw),
            parsed=False,
            skip_reason=f"parse_error:{exc}",
        )
    rule = StructuredRule(
        rule_id=rule_id,
        source=source,
        raw=raw,
        stages=parsed.stages,
        env=_with_prose(parsed.env, adjustment.env_position, adjustment.env_dialect),
        exception=_with_prose(
            parsed.exception,
            adjustment.exception_position,
            adjustment.exception_dialect,
        ),
        comment=adjustment.comment,
        sporadic=adjustment.sporadic,
    )
    apply_ipa_mappings_to_stages(rule.stages, ipa_mappings)
    apply_ipa_mappings_to_context(rule.env, ipa_mappings)
    apply_ipa_mappings_to_context(rule.exception, ipa_mappings)
    return StructuredRuleBuildResult(
        rule=rule,
        parsed=True,
        env_fallback=adjustment.env_fallback,
    )

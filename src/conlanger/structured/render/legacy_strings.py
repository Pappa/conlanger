"""Render typed structured rules to legacy index YAML field shapes (Option A)."""

from __future__ import annotations

from typing import Any

from conlanger.structured.models.contexts import Context
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.models.rule import StructuredRule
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

EnvExceptionValue = str | dict[str, Any] | None


class Tier1RenderError(TypeError):
    """Structured segment kind is not supported by the Tier-1 legacy renderer."""


def _render_modifier(modifier: Modifier) -> str:
    if modifier.optional:
        return f"({modifier.value})"
    return modifier.value


def _render_literal(segment: LiteralSegment) -> str:
    text = segment.value
    for modifier in segment.modifiers:
        text += _render_modifier(modifier)
    return text


def render_segment(segment: Segment) -> str:
    """Render one Tier-1 segment to an Index field substring."""
    if isinstance(segment, NullSegment):
        return "∅"
    if isinstance(segment, FocusSegment):
        return "_"
    if isinstance(segment, BoundarySegment):
        if segment.mark == "word":
            return "#"
        if segment.mark == "stem":
            return "$"
        return "%"
    if isinstance(segment, ClassSegment):
        text = segment.value
        for modifier in segment.modifiers:
            text += _render_modifier(modifier)
        return text
    if isinstance(segment, LiteralSegment):
        return _render_literal(segment)
    if isinstance(segment, OptionalSegment):
        return f"({render_seq(segment.items)})"
    if isinstance(segment, SetSegment):
        members = [render_seq(member) for member in segment.members]
        return "{" + ",".join(members) + "}"
    raise Tier1RenderError(
        f"segment kind {getattr(segment, 'kind', type(segment).__name__)} is not Tier-1"
    )


def render_seq(sequence: Seq) -> str:
    """Concatenate segments without separators (Index field convention)."""
    return "".join(render_segment(segment) for segment in sequence)


def render_stage(stage: Stage) -> str:
    """Render one spine stage; parallel correspondence joins slots with spaces."""
    return " ".join(render_seq(slot) for slot in stage.slots)


def _render_context_patterns(context: Context) -> str:
    parts = [render_seq(pattern) for pattern in context.patterns]
    return " ".join(part for part in parts if part)


def render_env_exception(context: Context | None) -> EnvExceptionValue:
    """Render structured env/exception to legacy YAML (string or IndexContext mapping)."""
    if context is None:
        return None
    if context.bindings:
        raise Tier1RenderError("context bindings are not Tier-1")
    context_text = _render_context_patterns(context)
    if context.position is None and context.dialect is None:
        return context_text or None
    payload: dict[str, Any] = {}
    if context_text:
        payload["context"] = context_text
    if context.position is not None:
        payload["position"] = context.position
    if context.dialect is not None:
        payload["dialect"] = context.dialect
    return payload


def render_legacy_rule_fields(rule: StructuredRule) -> dict[str, Any]:
    """Render typed stages/env/exception fields for one rule."""
    if rule.status == "skipped":
        return {"stages": [], "env": None, "exception": None}
    stages = [render_stage(stage) for stage in rule.stages]
    return {
        "stages": stages,
        "env": render_env_exception(rule.env),
        "exception": render_env_exception(rule.exception),
    }


def render_legacy_index_rule(rule: StructuredRule) -> dict[str, Any]:
    """Full legacy-shaped rule mapping for compile (preserves metadata fields)."""
    payload = rule.model_dump(mode="python", exclude_none=True)
    rendered = render_legacy_rule_fields(rule)
    payload["stages"] = rendered["stages"]
    payload["env"] = rendered["env"]
    payload["exception"] = rendered["exception"]
    return payload


def structured_index_to_legacy_document(document: StructuredIndex) -> dict[str, Any]:
    """Convert a structured index into a legacy index document for ``compile_rules``."""
    sections_out: list[dict[str, Any]] = []
    for section in document.sections:
        section_data = section.model_dump(mode="python", exclude_none=True)
        rules = section.rules
        if rules is not None:
            section_data["rules"] = [render_legacy_index_rule(rule) for rule in rules]
        sections_out.append(section_data)
    return {
        "name": document.name,
        "sections": sections_out,
    }

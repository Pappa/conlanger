"""Render typed structured rules to legacy index YAML field shapes (Option A)."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from typing import Any

from conlanger.structured.config.models import FeatureMapping
from conlanger.structured.models.contexts import Context
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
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
    SyllableSegment,
    VariationSegment,
    subscript_mark,
)
from conlanger.structured.render.feature_names import project_feature_inner
from conlanger.utils.flatten_nested_sets import flatten_nested_sets

_INDEX_STRESS = "\u201d"

EnvExceptionValue = str | dict[str, Any] | None
FeatureMappings = Mapping[str, FeatureMapping]


class Tier1RenderError(TypeError):
    """Structured segment kind is not supported by the legacy-string renderer."""


def _render_modifier(modifier: Modifier) -> str:
    if modifier.optional:
        return f"({modifier.value})"
    return modifier.value


def _render_subscript(subscript: Subscript) -> str:
    return subscript_mark(subscript.kind, subscript.index)


def _matrix_inner(
    features: list[Feature] | None,
    matrix_text: str | None,
    feature_mappings: FeatureMappings | None,
) -> str:
    inner = (
        matrix_text
        if matrix_text is not None
        else _synthesize_matrix_inner(features or [])
    )
    if feature_mappings:
        return project_feature_inner(inner, feature_mappings)
    return inner


def _has_matrix(segment: LiteralSegment | ClassSegment) -> bool:
    return bool(segment.features) or segment.matrix_text is not None


def _render_stress(segment: LiteralSegment | ClassSegment) -> str:
    return ":[+stress]" if segment.stressed else ""


def _render_matrix_suffix(
    segment: LiteralSegment | ClassSegment,
    feature_mappings: FeatureMappings | None,
) -> str:
    if not _has_matrix(segment):
        return ""
    inner = _matrix_inner(segment.features, segment.matrix_text, feature_mappings)
    opener = ":[" if segment.matrix_colon else "["
    return f"{opener}{inner}]"


def _render_stress_and_matrix(
    segment: LiteralSegment | ClassSegment,
    feature_mappings: FeatureMappings | None,
) -> str:
    if (
        segment.stressed
        and segment.matrix_colon
        and _has_matrix(segment)
        and isinstance(segment, LiteralSegment)
    ):
        inner = _matrix_inner(segment.features, segment.matrix_text, feature_mappings)
        return f":[+stress,{inner}]"
    return _render_stress(segment) + _render_matrix_suffix(segment, feature_mappings)


def _synthesize_matrix_inner(features: list[Feature]) -> str:
    parts: list[str] = []
    for feature in features:
        if feature.value in {"+", "-", "+ ", "- "}:
            parts.append(f"{feature.value}{feature.name}")
        elif feature.name == "tone" and feature.value:
            parts.append(f"tone:{feature.value}")
        elif feature.value:
            parts.append(f"{feature.value}{feature.name}")
        else:
            parts.append(feature.name)
    return ",".join(parts)


def _render_matrix(
    features: list[Feature] | None,
    matrix_text: str | None,
    feature_mappings: FeatureMappings | None,
) -> str:
    return f"[{_matrix_inner(features, matrix_text, feature_mappings)}]"


_PLAIN_LETTER_RE = re.compile(r"[a-z\u0250-\u02AF\u1D00-\u1DBF\u0370-\u03FF]")


def _stress_split_after_first_segment(
    segment: LiteralSegment | ClassSegment,
) -> tuple[str, str] | None:
    """Split a bare stressed literal that mixes in a length or other modifier mark.

    ``”elːa`` stresses the ``e``, not the word-final ``a``. A run of plain letters
    keeps the single-suffix shape, and so do hosts with modifiers, a subscript or
    a matrix.
    """
    value = segment.value
    if (
        not isinstance(segment, LiteralSegment)
        or not segment.stressed
        or len(value) < 2
        or segment.modifiers
        or segment.subscript is not None
        or segment.features
        or segment.matrix_text is not None
        or all(_PLAIN_LETTER_RE.fullmatch(char) for char in value)
    ):
        return None
    end = 1
    while end < len(value) and unicodedata.category(value[end]).startswith("M"):
        end += 1
    if end >= len(value):
        return None
    return value[:end], value[end:]


def _render_host(
    segment: LiteralSegment | ClassSegment,
    feature_mappings: FeatureMappings | None,
) -> str:
    text = segment.value
    split = _stress_split_after_first_segment(segment)
    if split is not None:
        head, tail = split
        return f"{head}:[+stress]{tail}"
    for modifier in segment.modifiers:
        text += _render_modifier(modifier)
    if segment.subscript is None:
        return text + _render_stress_and_matrix(segment, feature_mappings)
    # Legacy shape for a subscripted host: stress, subscript, then matrix
    # (``V:[+stress]₁[-long]``).
    return (
        text
        + _render_stress(segment)
        + _render_subscript(segment.subscript)
        + _render_matrix_suffix(segment, feature_mappings)
    )


def render_segment(
    segment: Segment,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> str:
    """Render one segment to an Index field substring."""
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
    if isinstance(segment, (LiteralSegment, ClassSegment)):
        return _render_host(segment, feature_mappings)
    if isinstance(segment, MatrixSegment):
        return _render_matrix(segment.features, segment.matrix_text, feature_mappings)
    if isinstance(segment, SyllableSegment):
        text = "U"
        if segment.features:
            text += _render_matrix(segment.features, None, feature_mappings)
        return text
    if isinstance(segment, OptionalSegment):
        return f"({render_seq(segment.items, feature_mappings=feature_mappings)})"
    if isinstance(segment, SetSegment):
        members = [
            render_seq(member, feature_mappings=feature_mappings)
            for member in segment.members
        ]
        text = "{" + ",".join(members) + "}"
        for modifier in segment.modifiers:
            text += _render_modifier(modifier)
        return text
    if isinstance(segment, VariationSegment):
        return "~".join(
            render_seq(alternative, feature_mappings=feature_mappings)
            for alternative in segment.alternatives
        )
    if isinstance(segment, GapSegment):
        if segment.repeat_of is None:
            return "…"
        return (
            "(…"
            + render_segment(segment.repeat_of, feature_mappings=feature_mappings)
            + ")"
        )
    raise Tier1RenderError(
        f"segment kind {getattr(segment, 'kind', type(segment).__name__)} "
        "is not supported"
    )


def render_seq(
    sequence: Seq,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> str:
    """Concatenate segments without separators (Index field convention)."""
    parts: list[str] = []
    for position, segment in enumerate(sequence):
        if _is_stress_after_group(sequence, position):
            parts.append(":[+stress]")
            continue
        parts.append(render_segment(segment, feature_mappings=feature_mappings))
    return "".join(parts)


def _is_stress_after_group(sequence: Seq, position: int) -> bool:
    """A lone ``”`` right after an optional group stresses it (legacy ``(…):[+stress]``)."""
    segment = sequence[position]
    return (
        position > 0
        and isinstance(segment, LiteralSegment)
        and segment.value == _INDEX_STRESS
        and isinstance(sequence[position - 1], OptionalSegment)
    )


def render_stage(
    stage: Stage,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> str:
    """Render one spine stage; parallel correspondence joins slots with spaces."""
    rendered = " ".join(
        render_seq(slot, feature_mappings=feature_mappings) for slot in stage.slots
    )
    return flatten_nested_sets(rendered)


def _render_bindings(
    context: Context,
    feature_mappings: FeatureMappings | None,
) -> str:
    parts: list[str] = []
    for binding in context.bindings:
        host = render_segment(binding.host, feature_mappings=feature_mappings)
        equals = ",".join(
            render_seq(item, feature_mappings=feature_mappings)
            for item in binding.equals
        )
        parts.append(f"{host} = {equals}")
    return ", ".join(parts)


def _render_context_patterns(
    context: Context,
    feature_mappings: FeatureMappings | None,
) -> str:
    parts = [
        flatten_nested_sets(render_seq(pattern, feature_mappings=feature_mappings))
        for pattern in context.patterns
    ]
    text = " ".join(part for part in parts if part)
    if context.bindings:
        binding_text = _render_bindings(context, feature_mappings)
        text = f"{text} {binding_text}".strip() if text else binding_text
    return text


def render_env_exception(
    context: Context | None,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> EnvExceptionValue:
    """Render structured env/exception to legacy YAML (string or IndexContext mapping)."""
    if context is None:
        return None
    context_text = _render_context_patterns(context, feature_mappings)
    if context.position is None and context.dialect is None:
        return context_text or None
    payload: dict[str, Any] = {}
    if context_text:
        payload["context"] = context_text
    if context.position is not None:
        payload["position"] = _render_position(context.position, feature_mappings)
    if context.dialect is not None:
        payload["dialect"] = context.dialect
    return payload


def _render_position(
    position: dict[str, bool | list[Seq]],
    feature_mappings: FeatureMappings | None,
) -> dict[str, Any]:
    rendered: dict[str, Any] = {}
    for key, value in position.items():
        if isinstance(value, bool):
            rendered[key] = value
            continue
        texts = [
            flatten_nested_sets(render_seq(sequence, feature_mappings=feature_mappings))
            for sequence in value
        ]
        rendered[key] = texts[0] if len(texts) == 1 else texts
    return rendered


def render_legacy_rule_fields(
    rule: StructuredRule,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> dict[str, Any]:
    """Render typed stages/env/exception fields for one rule."""
    if rule.status == "skipped":
        return {"stages": [], "env": None, "exception": None}
    stages = [
        render_stage(stage, feature_mappings=feature_mappings) for stage in rule.stages
    ]
    return {
        "stages": stages,
        "env": render_env_exception(rule.env, feature_mappings=feature_mappings),
        "exception": render_env_exception(
            rule.exception, feature_mappings=feature_mappings
        ),
    }


def render_legacy_index_rule(
    rule: StructuredRule,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> dict[str, Any]:
    """Full legacy-shaped rule mapping for compile (preserves metadata fields)."""
    payload = rule.model_dump(mode="python", exclude_none=True)
    rendered = render_legacy_rule_fields(rule, feature_mappings=feature_mappings)
    payload["stages"] = rendered["stages"]
    payload["env"] = rendered["env"]
    payload["exception"] = rendered["exception"]
    return payload


def structured_index_to_legacy_document(
    document: StructuredIndex,
    *,
    feature_mappings: FeatureMappings | None = None,
) -> dict[str, Any]:
    """Convert a structured index into a legacy index document for ``compile_rules``."""
    sections_out: list[dict[str, Any]] = []
    for section in document.sections:
        section_data = section.model_dump(mode="python", exclude_none=True)
        rules = section.rules
        if rules is not None:
            section_data["rules"] = [
                render_legacy_index_rule(rule, feature_mappings=feature_mappings)
                for rule in rules
            ]
        sections_out.append(section_data)
    return {
        "name": document.name,
        "sections": sections_out,
    }

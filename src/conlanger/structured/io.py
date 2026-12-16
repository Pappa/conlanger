"""Compact YAML load/dump for structured index documents (ADR-0019)."""

from __future__ import annotations

from typing import Any

import yaml
from pydantic import TypeAdapter

from conlanger.structured.models.contexts import Context
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    BoundarySegment,
    ClassSegment,
    FocusSegment,
    GapSegment,
    LiteralSegment,
    MatrixSegment,
    NullSegment,
    OptionalSegment,
    Segment,
    Seq,
    SetSegment,
    Stage,
    SyllableSegment,
    VariationSegment,
)

_SEGMENT_ADAPTER = TypeAdapter(Segment)


def _is_plain_literal(segment: Segment) -> bool:
    return (
        isinstance(segment, LiteralSegment)
        and not segment.modifiers
        and segment.subscript is None
        and segment.features is None
        and segment.matrix_text is None
        and not segment.matrix_colon
        and segment.stressed is None
    )


def _atom_dump(segment: LiteralSegment | ClassSegment) -> dict[str, Any]:
    data = segment.model_dump(mode="python", exclude_none=True)
    if not segment.modifiers:
        data.pop("modifiers", None)
    if not segment.matrix_colon:
        data.pop("matrix_colon", None)
    return data


def segment_to_structure(segment: Segment) -> Any:
    """Serialize one segment to its compact YAML structure."""
    if isinstance(segment, NullSegment):
        return None
    if isinstance(segment, FocusSegment):
        return "_"
    if isinstance(segment, BoundarySegment):
        if segment.mark == "word":
            return "#"
        if segment.mark == "stem":
            return "$"
        return "%"
    if _is_plain_literal(segment):
        return segment.value
    if isinstance(segment, (LiteralSegment, ClassSegment)):
        return _atom_dump(segment)
    if isinstance(segment, MatrixSegment):
        data: dict[str, Any] = {
            "kind": "matrix",
            "features": [f.model_dump(mode="python") for f in segment.features],
        }
        if segment.matrix_text is not None:
            data["matrix_text"] = segment.matrix_text
        return data
    if isinstance(segment, SetSegment):
        data: dict[str, Any] = {
            "kind": "set",
            "members": [seq_to_structure(member) for member in segment.members],
        }
        if segment.modifiers:
            data["modifiers"] = [
                modifier.model_dump(mode="python") for modifier in segment.modifiers
            ]
        return data
    if isinstance(segment, OptionalSegment):
        return {"kind": "optional", "items": seq_to_structure(segment.items)}
    if isinstance(segment, VariationSegment):
        return {
            "kind": "variation",
            "alternatives": [seq_to_structure(alt) for alt in segment.alternatives],
        }
    if isinstance(segment, GapSegment):
        data: dict[str, Any] = {"kind": "gap"}
        if segment.repeat_of is not None:
            data["repeat_of"] = segment_to_structure(segment.repeat_of)
        return data
    if isinstance(segment, SyllableSegment):
        data = {"kind": "syllable"}
        if segment.features is not None:
            data["features"] = [f.model_dump(mode="python") for f in segment.features]
        return data
    msg = f"unsupported segment type: {type(segment).__name__}"
    raise TypeError(msg)


def segment_from_structure(value: Any) -> Segment:
    """Parse compact YAML structure into a ``Segment``."""
    if value is None:
        return NullSegment()
    if isinstance(value, str):
        if value == "_":
            return FocusSegment()
        if value == "#":
            return BoundarySegment(mark="word")
        if value == "$":
            return BoundarySegment(mark="stem")
        if value == "%":
            return BoundarySegment(mark="syllable")
        return LiteralSegment(value=value)
    if isinstance(value, dict):
        kind = value.get("kind")
        if kind == "set":
            return SetSegment(
                members=[seq_from_structure(member) for member in value["members"]],
                modifiers=value.get("modifiers", []),
            )
        if kind == "optional":
            return OptionalSegment(items=seq_from_structure(value["items"]))
        if kind == "variation":
            return VariationSegment(
                alternatives=[seq_from_structure(alt) for alt in value["alternatives"]]
            )
        if kind == "gap":
            repeat = value.get("repeat_of")
            return GapSegment(
                repeat_of=segment_from_structure(repeat) if repeat is not None else None
            )
        return _SEGMENT_ADAPTER.validate_python(value)
    msg = f"unsupported segment structure value: {value!r}"
    raise TypeError(msg)


def seq_to_structure(sequence: Seq) -> list[Any]:
    return [segment_to_structure(item) for item in sequence]


def seq_from_structure(values: Any) -> Seq:
    if not isinstance(values, list):
        msg = f"slot sequence must be a list, got {type(values).__name__}"
        raise TypeError(msg)
    return [segment_from_structure(item) for item in values]


def stage_to_structure(stage: Stage) -> Any:
    if len(stage.slots) != 1:
        return {"slots": [seq_to_structure(slot) for slot in stage.slots]}
    slot = stage.slots[0]
    if len(slot) == 1:
        return segment_to_structure(slot[0])
    return seq_to_structure(slot)


def stage_from_structure(value: Any) -> Stage:
    if isinstance(value, dict) and "slots" in value:
        return Stage(slots=[seq_from_structure(slot) for slot in value["slots"]])
    if isinstance(value, list):
        return Stage(slots=[seq_from_structure(value)])
    return Stage(slots=[[segment_from_structure(value)]])


def context_to_structure(context: Context) -> dict[str, Any]:
    data: dict[str, Any] = {}
    if context.patterns:
        data["patterns"] = [seq_to_structure(pattern) for pattern in context.patterns]
    if context.bindings:
        data["bindings"] = [
            {
                "host": segment_to_structure(binding.host),
                "equals": [seq_to_structure(eq) for eq in binding.equals],
            }
            for binding in context.bindings
        ]
    if context.position is not None:
        data["position"] = _position_to_structure(context.position)
    if context.dialect is not None:
        data["dialect"] = context.dialect
    return data


def _position_to_structure(position: dict[str, Any]) -> dict[str, Any]:
    rendered: dict[str, Any] = {}
    for key, value in position.items():
        if isinstance(value, bool):
            rendered[key] = value
        else:
            rendered[key] = [seq_to_structure(sequence) for sequence in value]
    return rendered


def _position_from_structure(position: dict[str, Any]) -> dict[str, Any]:
    restored: dict[str, Any] = {}
    for key, value in position.items():
        if isinstance(value, bool):
            restored[key] = value
        elif isinstance(value, list):
            restored[key] = [seq_from_structure(sequence) for sequence in value]
        else:
            msg = f"unsupported position value for {key}: {value!r}"
            raise TypeError(msg)
    return restored


def context_from_structure(value: Any) -> Context:
    if not isinstance(value, dict):
        msg = f"context must be a mapping, got {type(value).__name__}"
        raise TypeError(msg)
    patterns = [seq_from_structure(pattern) for pattern in value.get("patterns", [])]
    bindings_raw = value.get("bindings", [])
    bindings = [
        {
            "host": segment_from_structure(item["host"]),
            "equals": [seq_from_structure(eq) for eq in item["equals"]],
        }
        for item in bindings_raw
    ]
    payload = {
        key: item
        for key, item in value.items()
        if key not in {"patterns", "bindings", "position"}
    }
    if value.get("position") is not None:
        payload["position"] = _position_from_structure(value["position"])
    return Context.model_validate(
        {
            **payload,
            "patterns": patterns,
            "bindings": bindings,
        }
    )


def rule_to_structure(rule: StructuredRule) -> dict[str, Any]:
    data = rule.model_dump(mode="python", exclude_none=True)
    data["stages"] = [stage_to_structure(stage) for stage in rule.stages]
    if rule.env is not None:
        data["env"] = context_to_structure(rule.env)
    if rule.exception is not None:
        data["exception"] = context_to_structure(rule.exception)
    return data


def rule_from_structure(value: dict[str, Any]) -> StructuredRule:
    payload = dict(value)
    payload["stages"] = [
        stage_from_structure(stage) for stage in value.get("stages", [])
    ]
    if "env" in value and value["env"] is not None:
        payload["env"] = context_from_structure(value["env"])
    if "exception" in value and value["exception"] is not None:
        payload["exception"] = context_from_structure(value["exception"])
    return StructuredRule.model_validate(payload)


def load_structured_rule(text: str) -> StructuredRule:
    """Parse one rule from a YAML document string."""
    loaded = yaml.safe_load(text)
    if not isinstance(loaded, dict):
        msg = "structured rule YAML must be a single mapping"
        raise TypeError(msg)
    return rule_from_structure(loaded)


def dump_structured_rule(rule: StructuredRule) -> str:
    """Emit compact YAML for one rule."""
    return yaml.safe_dump(
        rule_to_structure(rule),
        sort_keys=False,
        allow_unicode=True,
    )


def load_structured_index(text: str) -> StructuredIndex:
    """Parse a full structured index document."""
    loaded = yaml.safe_load(text)
    if not isinstance(loaded, dict):
        msg = "structured index YAML must be a mapping"
        raise TypeError(msg)
    sections = []
    for section in loaded.get("sections", []):
        section_payload = dict(section)
        rules = section.get("rules")
        if rules is not None:
            section_payload["rules"] = [rule_from_structure(rule) for rule in rules]
        sections.append(section_payload)
    return StructuredIndex.model_validate({**loaded, "sections": sections})


def dump_structured_index(document: StructuredIndex) -> str:
    """Emit compact YAML for a structured index document."""
    sections_out: list[dict[str, Any]] = []
    for section in document.sections:
        section_data = section.model_dump(mode="python", exclude_none=True)
        rules = section.rules
        if rules is not None:
            section_data["rules"] = [rule_to_structure(rule) for rule in rules]
        sections_out.append(section_data)
    payload = document.model_dump(mode="python", exclude_none=True)
    payload["sections"] = sections_out
    return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)

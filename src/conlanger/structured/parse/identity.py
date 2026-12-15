"""Identity-field parity between legacy and structured index documents."""

from __future__ import annotations

from typing import Any

from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.parse.models import IdentityMismatch, RuleIdentity


def collect_structured_identities(document: StructuredIndex) -> dict[str, RuleIdentity]:
    rows: dict[str, RuleIdentity] = {}
    for section in document.sections:
        for rule in section.rules or []:
            rows[rule.rule_id] = RuleIdentity(
                rule_id=rule.rule_id,
                section_index=section.index,
                section_name=section.section,
                raw=rule.raw,
                source=rule.source,
                status=rule.status,
            )
    return rows


def collect_legacy_identities(document: dict[str, Any]) -> dict[str, RuleIdentity]:
    rows: dict[str, RuleIdentity] = {}
    for section in document.get("sections") or []:
        section_index = section.get("index", "")
        section_name = section.get("section", "")
        for rule in section.get("rules") or []:
            rule_id = rule.get("rule_id") or ""
            if not rule_id:
                continue
            rows[rule_id] = RuleIdentity(
                rule_id=rule_id,
                section_index=section_index,
                section_name=section_name,
                raw=rule.get("raw", ""),
                source=rule.get("source", ""),
                status=rule.get("status"),
            )
    return rows


def compare_rule_identities(
    legacy: dict[str, RuleIdentity],
    structured: dict[str, RuleIdentity],
) -> list[IdentityMismatch]:
    mismatches: list[IdentityMismatch] = []
    legacy_ids = set(legacy)
    structured_ids = set(structured)
    for only in sorted(legacy_ids - structured_ids):
        mismatches.append(
            IdentityMismatch(
                rule_id=only,
                field="presence",
                legacy="present",
                structured="missing",
            )
        )
    for only in sorted(structured_ids - legacy_ids):
        mismatches.append(
            IdentityMismatch(
                rule_id=only,
                field="presence",
                legacy="missing",
                structured="present",
            )
        )
    for rule_id in sorted(legacy_ids & structured_ids):
        left = legacy[rule_id]
        right = structured[rule_id]
        for field_name in (
            "section_index",
            "section_name",
            "raw",
            "source",
            "status",
        ):
            legacy_value = getattr(left, field_name)
            structured_value = getattr(right, field_name)
            if legacy_value != structured_value:
                mismatches.append(
                    IdentityMismatch(
                        rule_id=rule_id,
                        field=field_name,
                        legacy=legacy_value,
                        structured=structured_value,
                    )
                )
    return mismatches

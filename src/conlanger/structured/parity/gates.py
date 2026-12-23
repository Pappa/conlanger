"""Cutover gates for structured vs legacy parity (0059 / ADR-0019)."""

from __future__ import annotations

from pathlib import Path

import yaml

from conlanger.structured.parity.inventory import summarize_inventory_parity
from conlanger.tools.compiled_rules_yaml import read_compiled_rules_yaml
from conlanger.utils.models import FrozenStrictModel

CUTOVER_THRESHOLD_PERCENT = 95.0


class DeviationEntry(FrozenStrictModel):
    rule_id: str
    reason: str
    owner_approved: bool = False
    approval_note: str = ""


class DeviationLedger(FrozenStrictModel):
    entries: tuple[DeviationEntry, ...] = ()


class InventorySplitGate(FrozenStrictModel):
    split: str
    match_rate: float
    passed: bool
    uncovered_rule_count: int
    waived_rule_count: int


class InventoryGateResult(FrozenStrictModel):
    passed: bool
    splits: tuple[InventorySplitGate, ...]


def _split_passes(match_rate: float, uncovered_rule_count: int) -> bool:
    if match_rate >= CUTOVER_THRESHOLD_PERCENT:
        return True
    return uncovered_rule_count == 0


def load_deviation_ledger(path: Path) -> DeviationLedger:
    """Load a deviation ledger. A missing file waives nothing."""
    if not path.is_file():
        return DeviationLedger()
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if raw is None:
        return DeviationLedger()
    if not isinstance(raw, dict):
        msg = f"deviation ledger must be a mapping: {path}"
        raise TypeError(msg)
    return DeviationLedger.model_validate(raw)


def waived_rule_ids(ledger: DeviationLedger | None) -> frozenset[str]:
    """Rule ids with an owner-approved entry. Blank reasons do not waive."""
    if ledger is None:
        return frozenset()
    return frozenset(
        entry.rule_id
        for entry in ledger.entries
        if entry.owner_approved and entry.reason.strip()
    )


def evaluate_inventory_gate(
    legacy_dir: Path,
    structured_dir: Path,
    ledger: DeviationLedger | None = None,
) -> InventoryGateResult:
    """Pass at ≥95% row-key agreement, or when every gap is an approved waiver."""
    approved = waived_rule_ids(ledger)
    summary = summarize_inventory_parity(legacy_dir, structured_dir)
    splits: list[InventorySplitGate] = []
    for row in summary.splits:
        waived = row.unmatched_rule_ids & approved
        uncovered = len(row.unmatched_rule_ids - approved)
        splits.append(
            InventorySplitGate(
                split=row.split,
                match_rate=row.match_rate,
                passed=_split_passes(row.match_rate, uncovered),
                uncovered_rule_count=uncovered,
                waived_rule_count=len(waived),
            )
        )
    return InventoryGateResult(
        passed=all(split.passed for split in splits),
        splits=tuple(splits),
    )


class CompiledGateResult(FrozenStrictModel):
    passed: bool
    match_rate: float
    rule_count: int
    identical_count: int
    uncovered_rule_count: int
    waived_rule_count: int


def _compiled_rule_bytes(document: dict[str, object]) -> dict[str, bytes]:
    grouped: dict[str, list[object]] = {}
    sections = document.get("sections") or []
    if not isinstance(sections, list):
        return {}
    for section in sections:
        if not isinstance(section, dict):
            continue
        rules = section.get("rules") or []
        if not isinstance(rules, list):
            continue
        for rule in rules:
            if not isinstance(rule, dict):
                continue
            rule_id = str(rule.get("rule_id", ""))
            grouped.setdefault(rule_id, []).append(rule)
    return {
        rule_id: yaml.safe_dump(entries, sort_keys=True, allow_unicode=True).encode(
            "utf-8"
        )
        for rule_id, entries in grouped.items()
    }


def evaluate_compiled_gate(
    legacy_path: Path,
    structured_path: Path,
    ledger: DeviationLedger | None = None,
) -> CompiledGateResult:
    """Pass when ≥95% of rules have byte-identical compiled entries."""
    legacy_bytes = _compiled_rule_bytes(read_compiled_rules_yaml(legacy_path))
    structured_bytes = _compiled_rule_bytes(read_compiled_rules_yaml(structured_path))
    rule_ids = set(legacy_bytes) | set(structured_bytes)
    identical = {
        rule_id
        for rule_id in rule_ids
        if legacy_bytes.get(rule_id) == structured_bytes.get(rule_id)
    }
    differing = frozenset(rule_ids - identical)
    approved = waived_rule_ids(ledger)
    waived = differing & approved
    uncovered = len(differing - approved)
    rule_count = len(rule_ids)
    match_rate = (100.0 * len(identical) / rule_count) if rule_count else 100.0
    return CompiledGateResult(
        passed=_split_passes(match_rate, uncovered),
        match_rate=match_rate,
        rule_count=rule_count,
        identical_count=len(identical),
        uncovered_rule_count=uncovered,
        waived_rule_count=len(waived),
    )


def format_compiled_gate(result: CompiledGateResult) -> str:
    status = "PASS" if result.passed else "FAIL"
    return (
        f"compiled_gate={status} match_rate={result.match_rate:.2f}% "
        f"threshold={CUTOVER_THRESHOLD_PERCENT:.2f}% "
        f"rules={result.rule_count} identical={result.identical_count} "
        f"uncovered_rules={result.uncovered_rule_count} "
        f"waived_rules={result.waived_rule_count}"
    )


def format_inventory_gate(result: InventoryGateResult) -> str:
    lines = [f"inventory_gate={'PASS' if result.passed else 'FAIL'}"]
    for row in result.splits:
        lines.append(
            f"  {row.split} gate={'PASS' if row.passed else 'FAIL'} "
            f"match_rate={row.match_rate:.2f}% "
            f"threshold={CUTOVER_THRESHOLD_PERCENT:.2f}% "
            f"uncovered_rules={row.uncovered_rule_count} "
            f"waived_rules={row.waived_rule_count}"
        )
    return "\n".join(lines)

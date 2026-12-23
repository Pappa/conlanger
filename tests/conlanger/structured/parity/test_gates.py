"""Cutover gates for inventory row agreement and compiled-rule byte identity."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from conlanger.structured.parity.gates import (
    evaluate_compiled_gate,
    evaluate_inventory_gate,
    format_compiled_gate,
    format_inventory_gate,
    load_deviation_ledger,
    waived_rule_ids,
)
from conlanger.tools.index_inventory import INVENTORY_SUCCESS_CSV_NAME


def _write_success(directory: Path, rows: list[dict[str, str]]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(directory / INVENTORY_SUCCESS_CSV_NAME, index=False)


def test_inventory_gate_fails_when_a_split_is_below_95_percent(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy"
    structured = tmp_path / "structured"
    shared = {
        "section_index": "1",
        "section_name": "S",
        "alt_idx": "",
        "step_idx": "",
        "source": "x",
        "ok": "OK",
        "rule": "a > b",
    }
    _write_success(
        legacy,
        [
            {**shared, "rule_id": "kept"},
            {**shared, "rule_id": "only-legacy"},
        ],
    )
    _write_success(structured, [{**shared, "rule_id": "kept"}])

    result = evaluate_inventory_gate(legacy, structured)
    text = format_inventory_gate(result)

    assert result.passed is False
    assert "inventory_gate=FAIL" in text
    assert "rule-inventory-success.csv" in text
    assert "match_rate=50.00%" in text
    assert "uncovered_rules=1" in text


def test_inventory_gate_passes_at_95_percent(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy"
    structured = tmp_path / "structured"
    shared = {
        "section_index": "1",
        "section_name": "S",
        "alt_idx": "",
        "step_idx": "",
        "source": "x",
        "ok": "OK",
        "rule": "a > b",
    }
    legacy_rows = [{**shared, "rule_id": f"r{index}"} for index in range(20)]
    structured_rows = legacy_rows[:19]
    _write_success(legacy, legacy_rows)
    _write_success(structured, structured_rows)

    result = evaluate_inventory_gate(legacy, structured)

    assert result.passed is True
    assert "inventory_gate=PASS" in format_inventory_gate(result)
    success = result.splits[0]
    assert success.match_rate == 95.0


def _half_match_dirs(tmp_path: Path) -> tuple[Path, Path]:
    legacy = tmp_path / "legacy"
    structured = tmp_path / "structured"
    shared = {
        "section_index": "1",
        "section_name": "S",
        "alt_idx": "",
        "step_idx": "",
        "source": "x",
        "ok": "OK",
        "rule": "a > b",
    }
    _write_success(
        legacy,
        [
            {**shared, "rule_id": "kept"},
            {**shared, "rule_id": "only-legacy"},
        ],
    )
    _write_success(structured, [{**shared, "rule_id": "kept"}])
    return legacy, structured


def test_approved_ledger_waives_every_subthreshold_rule(tmp_path: Path) -> None:
    legacy, structured = _half_match_dirs(tmp_path)
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: only-legacy\n"
        "    reason: structured keeps this rule in comment\n"
        "    owner_approved: true\n"
        "    approval_note: owner accepted the prose fallback\n",
        encoding="utf-8",
    )

    result = evaluate_inventory_gate(
        legacy,
        structured,
        load_deviation_ledger(ledger_path),
    )
    text = format_inventory_gate(result)

    assert result.passed is True
    assert "inventory_gate=PASS" in text
    assert "match_rate=50.00%" in text
    assert "uncovered_rules=0" in text
    assert "waived_rules=1" in text


def test_unapproved_ledger_does_not_waive(tmp_path: Path) -> None:
    legacy, structured = _half_match_dirs(tmp_path)
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: only-legacy\n"
        "    reason: documented but not approved\n"
        "    owner_approved: false\n",
        encoding="utf-8",
    )

    result = evaluate_inventory_gate(
        legacy,
        structured,
        load_deviation_ledger(ledger_path),
    )

    assert result.passed is False
    assert "inventory_gate=FAIL" in format_inventory_gate(result)


def test_approval_is_per_entry(tmp_path: Path) -> None:
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: approved\n"
        "    reason: fine\n"
        "    owner_approved: true\n"
        "  - rule_id: pending\n"
        "    reason: fine\n",
        encoding="utf-8",
    )

    ledger = load_deviation_ledger(ledger_path)

    assert waived_rule_ids(ledger) == frozenset({"approved"})


def test_blank_reason_does_not_waive(tmp_path: Path) -> None:
    legacy, structured = _half_match_dirs(tmp_path)
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: only-legacy\n"
        "    reason: '   '\n"
        "    owner_approved: true\n",
        encoding="utf-8",
    )

    result = evaluate_inventory_gate(
        legacy,
        structured,
        load_deviation_ledger(ledger_path),
    )

    assert result.passed is False


def test_ledger_must_name_every_subthreshold_rule(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy"
    structured = tmp_path / "structured"
    shared = {
        "section_index": "1",
        "section_name": "S",
        "alt_idx": "",
        "step_idx": "",
        "source": "x",
        "ok": "OK",
        "rule": "a > b",
    }
    _write_success(
        legacy,
        [
            {**shared, "rule_id": "kept"},
            {**shared, "rule_id": "gap-a"},
            {**shared, "rule_id": "gap-b"},
        ],
    )
    _write_success(structured, [{**shared, "rule_id": "kept"}])
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: gap-a\n"
        "    reason: one of two gaps\n"
        "    owner_approved: true\n",
        encoding="utf-8",
    )

    result = evaluate_inventory_gate(
        legacy,
        structured,
        load_deviation_ledger(ledger_path),
    )
    text = format_inventory_gate(result)

    assert result.passed is False
    assert "uncovered_rules=1" in text
    assert "waived_rules=1" in text


def _write_compiled(path: Path, rules: list[tuple[str, str]]) -> None:
    lines = [
        "schema_version: 4",
        "sections:",
        "- section: S",
        "  index: '1'",
        "  rules:",
    ]
    for rule_id, rule in rules:
        lines.append(f"  - rule_id: {rule_id}")
        lines.append(f"    rule: {rule}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_compiled_gate_fails_when_rule_entry_bytes_differ(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy.yml"
    structured = tmp_path / "structured.yml"
    _write_compiled(legacy, [("r1", "a > b"), ("r2", "c > d")])
    _write_compiled(structured, [("r1", "a > b"), ("r2", "c > e")])

    result = evaluate_compiled_gate(legacy, structured)
    text = format_compiled_gate(result)

    assert result.passed is False
    assert result.match_rate == 50.0
    assert "compiled_gate=FAIL" in text
    assert "match_rate=50.00%" in text
    assert "rules=2" in text
    assert "identical=1" in text
    assert "uncovered_rules=1" in text


def test_approved_ledger_waives_compiled_byte_diff(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy.yml"
    structured = tmp_path / "structured.yml"
    _write_compiled(legacy, [("r1", "a > b"), ("r2", "c > d")])
    _write_compiled(structured, [("r1", "a > b"), ("r2", "c > e")])
    ledger_path = tmp_path / "ledger.yml"
    ledger_path.write_text(
        "entries:\n"
        "  - rule_id: r2\n"
        "    reason: intentional render difference\n"
        "    owner_approved: true\n",
        encoding="utf-8",
    )

    result = evaluate_compiled_gate(
        legacy,
        structured,
        load_deviation_ledger(ledger_path),
    )
    text = format_compiled_gate(result)

    assert result.passed is True
    assert "compiled_gate=PASS" in text
    assert "match_rate=50.00%" in text
    assert "uncovered_rules=0" in text
    assert "waived_rules=1" in text

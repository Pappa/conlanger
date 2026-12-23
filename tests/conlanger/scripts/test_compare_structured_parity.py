import sys
from pathlib import Path

import pandas as pd

from conlanger.scripts import compare_structured_parity as mod
from tests.conlanger.structured_fixture_paths import (
    RENDER_GOLDEN_SLICE_HTML,
    RENDER_GOLDEN_SLICE_LEGACY_YAML,
)

_GOLDEN_SLICE_ARGS = [
    "--html",
    str(RENDER_GOLDEN_SLICE_HTML),
    "--legacy-yaml",
    str(RENDER_GOLDEN_SLICE_LEGACY_YAML),
]


def test_compare_structured_parity_identity_gate_passes(
    capsys, monkeypatch, tmp_path: Path
):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            *_GOLDEN_SLICE_ARGS,
            "--parse-dir",
            str(tmp_path / "parse"),
        ],
    )
    assert mod.main() == 0
    out = capsys.readouterr().out
    assert "identity_gate=PASS" in out
    assert "match_rate=100.00%" in out


def test_compare_structured_parity_missing_html(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--html",
            str(tmp_path / "missing.html"),
        ],
    )
    assert mod.main() == 1


def test_compare_structured_parity_inventory_gate_missing_legacy_dir(
    tmp_path: Path, monkeypatch
):
    structured_dir = tmp_path / "structured"
    structured_dir.mkdir()
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "inventory",
            "--legacy-inventory-dir",
            str(tmp_path / "missing"),
            "--structured-inventory-dir",
            str(structured_dir),
        ],
    )
    assert mod.main() == 1


def test_compare_structured_parity_inventory_gate_missing_structured_dir(
    tmp_path: Path, monkeypatch
):
    legacy_dir = tmp_path / "legacy"
    legacy_dir.mkdir()
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "inventory",
            "--legacy-inventory-dir",
            str(legacy_dir),
            "--structured-inventory-dir",
            str(tmp_path / "missing"),
        ],
    )
    assert mod.main() == 1


def _write_split_csv(directory: Path, name: str, rule_ids: list[str]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "section_index": "1",
            "section_name": "S",
            "rule_id": rule_id,
            "alt_idx": "",
            "step_idx": "",
            "source": "x",
            "ok": "OK",
            "rule": "a > b",
        }
        for rule_id in rule_ids
    ]
    pd.DataFrame(rows).to_csv(directory / name, index=False)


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


def test_compare_structured_parity_inventory_gate_fails_below_threshold(
    capsys, tmp_path: Path, monkeypatch
):
    legacy_dir = tmp_path / "legacy"
    structured_dir = tmp_path / "structured"
    _write_split_csv(legacy_dir, "rule-inventory-success.csv", ["kept", "only-legacy"])
    _write_split_csv(structured_dir, "rule-inventory-success.csv", ["kept"])
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "inventory",
            "--legacy-inventory-dir",
            str(legacy_dir),
            "--structured-inventory-dir",
            str(structured_dir),
            "--ledger",
            str(tmp_path / "missing-ledger.yml"),
        ],
    )
    assert mod.main() == 1
    out = capsys.readouterr().out
    assert "inventory_gate=FAIL" in out
    assert "match_rate=50.00%" in out


def test_compare_structured_parity_compiled_gate_fails_on_byte_diff(
    capsys, tmp_path: Path, monkeypatch
):
    legacy = tmp_path / "legacy.yml"
    structured = tmp_path / "structured.yml"
    _write_compiled(legacy, [("r1", "a > b"), ("r2", "c > d")])
    _write_compiled(structured, [("r1", "a > b"), ("r2", "c > e")])
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "compiled",
            "--legacy-compiled",
            str(legacy),
            "--structured-compiled",
            str(structured),
            "--ledger",
            str(tmp_path / "missing-ledger.yml"),
        ],
    )
    assert mod.main() == 1
    out = capsys.readouterr().out
    assert "compiled_gate=FAIL" in out
    assert "match_rate=50.00%" in out


def test_compare_structured_parity_compiled_gate_passes_when_ledger_covers_diff(
    capsys, tmp_path: Path, monkeypatch
):
    legacy = tmp_path / "legacy.yml"
    structured = tmp_path / "structured.yml"
    ledger = tmp_path / "ledger.yml"
    _write_compiled(legacy, [("r1", "a > b")])
    _write_compiled(structured, [("r1", "a > c")])
    ledger.write_text(
        "entries:\n"
        "  - rule_id: r1\n"
        "    reason: approved render difference\n"
        "    owner_approved: true\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "compiled",
            "--legacy-compiled",
            str(legacy),
            "--structured-compiled",
            str(structured),
            "--ledger",
            str(ledger),
        ],
    )
    assert mod.main() == 0
    out = capsys.readouterr().out
    assert "compiled_gate=PASS" in out
    assert "waived_rules=1" in out


def test_compare_structured_parity_inventory_gate(tmp_path: Path, monkeypatch):
    legacy_dir = tmp_path / "legacy"
    structured_dir = tmp_path / "structured"
    legacy_dir.mkdir()
    structured_dir.mkdir()
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--gate",
            "inventory",
            "--legacy-inventory-dir",
            str(legacy_dir),
            "--structured-inventory-dir",
            str(structured_dir),
        ],
    )
    assert mod.main() == 0


def test_compare_structured_parity_all_gate_runs_identity_and_inventory(
    capsys, monkeypatch, tmp_path: Path
):
    legacy_dir = tmp_path / "legacy"
    structured_dir = tmp_path / "structured"
    legacy_dir.mkdir()
    structured_dir.mkdir()
    compiled = tmp_path / "compiled.yml"
    _write_compiled(compiled, [("r1", "a > b")])
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            *_GOLDEN_SLICE_ARGS,
            "--parse-dir",
            str(tmp_path / "parse"),
            "--gate",
            "all",
            "--legacy-inventory-dir",
            str(legacy_dir),
            "--structured-inventory-dir",
            str(structured_dir),
            "--legacy-compiled",
            str(compiled),
            "--structured-compiled",
            str(compiled),
            "--ledger",
            str(tmp_path / "missing-ledger.yml"),
        ],
    )
    assert mod.main() == 0
    out = capsys.readouterr().out
    assert "identity_gate=PASS" in out
    assert "inventory_parity_summary" in out
    assert "inventory_gate=PASS" in out
    assert "compiled_gate=PASS" in out


def test_compare_structured_parity_missing_legacy_yaml(tmp_path: Path, monkeypatch):
    html_path = tmp_path / "index.html"
    html_path.write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare_structured_parity",
            "--html",
            str(html_path),
            "--legacy-yaml",
            str(tmp_path / "missing.yml"),
        ],
    )
    assert mod.main() == 1


def test_emit_identity_gate_result_failure(capsys, tmp_path: Path) -> None:
    from conlanger.structured.parse.models import IdentityMismatch

    mismatches = [
        IdentityMismatch(
            rule_id="r1",
            field="raw",
            legacy="a",
            structured="b",
        )
    ]
    assert (
        mod.emit_identity_gate_result(
            mismatches=mismatches,
            total_rules=1,
            parse_dir=tmp_path / "parse",
        )
        == 1
    )
    out = capsys.readouterr().out
    assert "identity_gate=FAIL" in out
    assert "first_mismatches" in out


def test_emit_identity_gate_result_pass(capsys, tmp_path: Path) -> None:
    assert (
        mod.emit_identity_gate_result(
            mismatches=[],
            total_rules=3,
            parse_dir=tmp_path / "parse",
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "identity_gate=PASS" in out
    assert "match_rate=100.00%" in out


def test_format_identity_gate_line_reports_failure(tmp_path: Path) -> None:
    from conlanger.structured.parse.models import IdentityMismatch

    mismatches = [
        IdentityMismatch(
            rule_id="r1",
            field="raw",
            legacy="a",
            structured="b",
        )
    ]
    line = mod.format_identity_gate_line(
        mismatches=mismatches,
        total_rules=1,
        parse_dir=tmp_path / "parse",
    )
    assert "identity_gate=FAIL" in line
    report = "\n".join(mod.format_identity_mismatch_report(mismatches))
    assert "first_mismatches" in report
    assert "r1" in report


def test_format_identity_mismatch_report_truncates_long_lists() -> None:
    from conlanger.structured.parse.models import IdentityMismatch

    mismatches = [
        IdentityMismatch(
            rule_id=f"rule-{index}",
            field="raw",
            legacy="a",
            structured="b",
        )
        for index in range(21)
    ]
    report = "\n".join(mod.format_identity_mismatch_report(mismatches))
    assert "... and 1 more" in report

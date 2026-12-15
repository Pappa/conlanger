import sys
from pathlib import Path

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
        ],
    )
    assert mod.main() == 0
    out = capsys.readouterr().out
    assert "identity_gate=PASS" in out
    assert "inventory_parity_summary" in out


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

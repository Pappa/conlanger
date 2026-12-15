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


def test_compare_structured_parity_identity_gate_passes(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["compare_structured_parity", *_GOLDEN_SLICE_ARGS])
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


def test_compare_structured_parity_reports_identity_failure(capsys, monkeypatch):
    from conlanger.structured.parse.models import IdentityMismatch

    monkeypatch.setattr(sys, "argv", ["compare_structured_parity"])
    monkeypatch.setattr(
        mod,
        "compare_rule_identities",
        lambda _legacy, _structured: [
            IdentityMismatch(
                rule_id="r1",
                field="raw",
                legacy="a",
                structured="b",
            )
        ],
    )
    monkeypatch.setattr(
        mod,
        "collect_legacy_identities",
        lambda _doc: {"r1": object()},
    )
    monkeypatch.setattr(
        mod,
        "collect_structured_identities",
        lambda _doc: {"r1": object()},
    )
    assert mod.main() == 1
    out = capsys.readouterr().out
    assert "identity_gate=FAIL" in out
    assert "first_mismatches" in out

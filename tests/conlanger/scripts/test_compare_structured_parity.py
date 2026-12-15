import sys
from pathlib import Path

from conlanger.scripts import compare_structured_parity as mod


def test_compare_structured_parity_identity_gate_passes(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["compare_structured_parity"])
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


def test_compare_structured_parity_unimplemented_gate(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["compare_structured_parity", "--gate", "all"],
    )
    assert mod.main() == 2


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

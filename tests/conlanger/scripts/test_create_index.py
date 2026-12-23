"""Tests for ``create_index`` CLI."""

from __future__ import annotations

import sys
from pathlib import Path

from conlanger.scripts import create_index as mod
from conlanger.structured.config.models import ManualMapping, ParserConfig
from tests.conlanger.structured_fixture_paths import RENDER_GOLDEN_SLICE_HTML


def test_create_index_smoke(tmp_path: Path, monkeypatch) -> None:
    yaml_out = tmp_path / "index.yml"
    parse_dir = tmp_path / "parse"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "create_index",
            "--html",
            str(RENDER_GOLDEN_SLICE_HTML),
            "--yaml-out",
            str(yaml_out),
            "--parse-dir",
            str(parse_dir),
        ],
    )
    assert mod.main() == 0
    assert yaml_out.is_file()
    assert (parse_dir / "unparsed_rules.csv").is_file()


def test_create_index_missing_html(tmp_path: Path, monkeypatch) -> None:
    missing = tmp_path / "missing.html"
    monkeypatch.setattr(
        sys,
        "argv",
        ["create_index", "--html", str(missing)],
    )
    assert mod.main() == 1


def test_create_index_warns_about_unmatched_config(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    config = ParserConfig(
        corrections={"no-such-rule": "a → b"},
        manual_mappings=[ManualMapping(from_text="no such text", to_text="x")],
    )
    monkeypatch.setattr(mod, "load_parser_config", lambda: config)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "create_index",
            "--html",
            str(RENDER_GOLDEN_SLICE_HTML),
            "--yaml-out",
            str(tmp_path / "index.yml"),
            "--parse-dir",
            str(tmp_path / "parse"),
        ],
    )
    assert mod.main() == 0
    err = capsys.readouterr().err
    assert "unmatched manual mapping from='no such text'" in err
    assert "unmatched correction rule_id='no-such-rule'" in err

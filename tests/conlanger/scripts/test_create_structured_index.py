"""Tests for ``create_structured_index`` CLI."""

from __future__ import annotations

import sys
from pathlib import Path

from conlanger.scripts import create_structured_index as mod
from tests.conlanger.structured_fixture_paths import RENDER_GOLDEN_SLICE_HTML


def test_create_structured_index_smoke(tmp_path: Path, monkeypatch) -> None:
    yaml_out = tmp_path / "structured.yml"
    parse_dir = tmp_path / "parse"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "create_structured_index",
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


def test_create_structured_index_missing_html(tmp_path: Path, monkeypatch) -> None:
    missing = tmp_path / "missing.html"
    monkeypatch.setattr(
        sys,
        "argv",
        ["create_structured_index", "--html", str(missing)],
    )
    assert mod.main() == 1

"""Tests for ``compile_structured_rules`` CLI."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

from conlanger.scripts import compile_structured_rules as mod
from conlanger.scripts import create_structured_index as create_mod
from conlanger.scripts import validate_rules as validate_mod
from tests.conlanger.structured_fixture_paths import (
    RENDER_GOLDEN_SLICE_HTML,
    RENDER_GOLDEN_SLICE_STRUCTURED_YAML,
)


def test_compile_structured_rules_missing_yaml(tmp_path: Path, monkeypatch) -> None:
    missing = tmp_path / "missing.yml"
    monkeypatch.setattr(
        sys,
        "argv",
        ["compile_structured_rules", "--yaml-in", str(missing)],
    )
    assert mod.main() == 1


def test_compile_structured_rules_writes_compiled_yaml(
    tmp_path: Path, monkeypatch
) -> None:
    compiled_out = tmp_path / "asca_rules.yml"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compile_structured_rules",
            "--yaml-in",
            str(RENDER_GOLDEN_SLICE_STRUCTURED_YAML),
            "--compiled-out",
            str(compiled_out),
        ],
    )
    assert mod.main() == 0
    assert compiled_out.is_file()
    text = compiled_out.read_text(encoding="utf-8")
    assert "schema_version" in text
    assert "rules:" in text


def test_structured_pipeline_smoke_no_legacy_inventory_writes(
    tmp_path: Path, monkeypatch
) -> None:
    """Small HTML slice → structured YAML → compile → validate (isolated inventory)."""
    repo_root = Path(__file__).resolve().parents[3]
    work = repo_root / "tests" / "tmp" / tmp_path.name
    work.mkdir(parents=True, exist_ok=True)
    yaml_out = work / "structured.yml"
    parse_dir = work / "parse"
    compiled_out = work / "compile" / "asca_rules.yml"
    inventory_dir = work / "structured-inventory"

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
    assert create_mod.main() == 0

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compile_structured_rules",
            "--yaml-in",
            str(yaml_out),
            "--compiled-out",
            str(compiled_out),
        ],
    )
    assert mod.main() == 0

    legacy_inventory = Path("diagnostics/inventory")
    changelog_before = (
        (legacy_inventory / "rule-inventory-changelog.csv").read_text(encoding="utf-8")
        if (legacy_inventory / "rule-inventory-changelog.csv").is_file()
        else ""
    )

    fake_asca = work / "fake-asca"
    fake_asca.write_text("", encoding="utf-8")
    with (
        patch.object(
            validate_mod, "validation_asca_command", return_value=str(fake_asca)
        ),
        patch.object(validate_mod, "asca_supports_validate", return_value=True),
        patch.object(validate_mod, "asca_version", return_value="0.10.3"),
        patch("conlanger.tools.index_inventory.validate_asca", return_value=True),
        patch(
            "conlanger.tools.index_inventory.validate_asca_body",
            return_value=True,
        ),
    ):
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "validate_rules",
                "--compiled-in",
                str(compiled_out),
                "--inventory-dir",
                str(inventory_dir),
                "--limit",
                "20",
            ],
        )
        assert validate_mod.main() == 0

    if (legacy_inventory / "rule-inventory-changelog.csv").is_file():
        changelog_after = (legacy_inventory / "rule-inventory-changelog.csv").read_text(
            encoding="utf-8"
        )
        assert changelog_after == changelog_before

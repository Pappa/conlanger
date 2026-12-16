"""Tests for ``compile_structured_rules`` CLI."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from conlanger.scripts import compile_structured_rules as mod
from conlanger.scripts import create_structured_index as create_mod
from conlanger.scripts import validate_rules as validate_mod
from conlanger.tools.compiled_rule_shape import compiled_rule_validation_specs
from conlanger.tools.compiled_rules_yaml import read_compiled_rules_yaml
from tests.conlanger.structured_fixture_paths import (
    COMPILE_FANOUT_GOLDEN_STRUCTURED_YAML,
    RENDER_GOLDEN_SLICE_HTML,
    RENDER_GOLDEN_SLICE_STRUCTURED_YAML,
)

_REPO_ROOT = Path(__file__).resolve().parents[3]
_LEGACY_COMPILED_YAML = _REPO_ROOT / "diagnostics" / "compile" / "asca_rules.yml"
_LEGACY_INVENTORY_DIR = _REPO_ROOT / "diagnostics" / "inventory"
_INVENTORY_SPLITS = (
    "rule-inventory-success.csv",
    "rule-inventory-error.csv",
    "rule-inventory-skipped.csv",
)
_FANOUT_KEYS = (
    "input",
    "output",
    "env",
    "exception",
    "rule",
    "steps",
    "alternatives",
    "compile_error",
    "status",
)
# Chain, aligned parallel, mixed parallel null, unequal slots, nested set,
# optional output, composed chain (alternatives of steps).
_FANOUT_RULE_IDS = (
    "Proto-Omotic-dʒ",
    "Proto-Omotic-dz-ʃ-tʃ",
    "Bench-x2-s3",
    "Shark-Bay-ɣ-s-d",
    "Egyptian-Arabic-s,zˤ,ʒʃ",
    "Dizin-ʒ",
    "Balinese-r",
)


def _fanout_fields(entry: dict) -> dict:
    return {key: entry[key] for key in _FANOUT_KEYS if key in entry}


def _compiled_rules_by_id(path: Path) -> dict[str, dict]:
    document = read_compiled_rules_yaml(path)
    return {
        rule["rule_id"]: rule
        for section in document["sections"]
        for rule in section.get("rules") or []
        if rule.get("rule_id")
    }


def _branch_index_key(value: object) -> str:
    """Canonical inventory branch index: blank stays blank, ``1.0`` becomes ``1``."""
    if value is None or value == "":
        return ""
    try:
        return str(int(float(value)))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return str(value)


def _fanout_index_pairs(entry: dict) -> list[tuple[str, str]]:
    return sorted(
        (_branch_index_key(step_idx), _branch_index_key(alt_idx))
        for _line, step_idx, alt_idx in compiled_rule_validation_specs(entry)
    )


def _legacy_inventory_index_pairs(rule_id: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for name in _INVENTORY_SPLITS:
        with (_LEGACY_INVENTORY_DIR / name).open(
            encoding="utf-8", newline=""
        ) as handle:
            for row in csv.DictReader(handle):
                if row["rule_id"] != rule_id:
                    continue
                pairs.append(
                    (
                        _branch_index_key(row["step_idx"]),
                        _branch_index_key(row["alt_idx"]),
                    )
                )
    return sorted(pairs)


@pytest.fixture(scope="module")
def fanout_compiled_by_id(tmp_path_factory: pytest.TempPathFactory) -> dict[str, dict]:
    compiled_out = tmp_path_factory.mktemp("fanout") / "asca_rules.yml"
    previous = sys.argv
    sys.argv = [
        "compile_structured_rules",
        "--yaml-in",
        str(COMPILE_FANOUT_GOLDEN_STRUCTURED_YAML),
        "--compiled-out",
        str(compiled_out),
    ]
    try:
        assert mod.main() == 0
    finally:
        sys.argv = previous
    return _compiled_rules_by_id(compiled_out)


@pytest.fixture(scope="module")
def legacy_compiled_by_id() -> dict[str, dict]:
    return _compiled_rules_by_id(_LEGACY_COMPILED_YAML)


@pytest.mark.parametrize("rule_id", _FANOUT_RULE_IDS)
def test_default_compile_matches_legacy_fanout_shape(
    rule_id: str,
    fanout_compiled_by_id: dict[str, dict],
    legacy_compiled_by_id: dict[str, dict],
) -> None:
    """Validate-profile default: v4 steps/alternatives match committed asca_rules.yml."""
    assert _fanout_fields(fanout_compiled_by_id[rule_id]) == _fanout_fields(
        legacy_compiled_by_id[rule_id]
    )


@pytest.mark.parametrize("rule_id", _FANOUT_RULE_IDS)
def test_golden_inventory_indices_match_legacy_validate_run(
    rule_id: str,
    fanout_compiled_by_id: dict[str, dict],
) -> None:
    """Same (step_idx, alt_idx) rows as the committed legacy validate inventory."""
    assert _fanout_index_pairs(fanout_compiled_by_id[rule_id]) == (
        _legacy_inventory_index_pairs(rule_id)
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

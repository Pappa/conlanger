"""Tests for ``structured.config.loaders`` (task 0064)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from conlanger.structured.config import loaders as loaders_mod
from conlanger.structured.config.loaders import (
    _load_yaml_dict,
    _load_yaml_list,
    config_root,
    load_compiler_config_stub,
    load_index_corrections,
    load_manual_mappings,
    load_parser_config,
)
from conlanger.structured.config.models import ManualMapping, SkipRule, SkipSection

_REPO_ROOT = Path(__file__).resolve().parents[3]
_CONFIG_PARSER = _REPO_ROOT / "config" / "parser"


def test_structured_config_package_has_no_ingest_or_compile_imports():
    root = _REPO_ROOT / "src" / "conlanger" / "structured" / "config"
    forbidden = ("conlanger.ingest", "conlanger.compile")
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(
                        alias.name.startswith(prefix) for prefix in forbidden
                    ), f"{path}: import {alias.name}"
            if isinstance(node, ast.ImportFrom) and node.module:
                assert not any(
                    node.module.startswith(prefix) for prefix in forbidden
                ), f"{path}: from {node.module}"


def test_load_index_corrections_default_path_uses_config_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    parser_dir = tmp_path / "parser"
    parser_dir.mkdir()
    (parser_dir / "index_corrections.yml").write_text(
        "rules:\n  - rule:\n      id: z\n      content: m → n\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(loaders_mod, "_CONFIG_ROOT", tmp_path)
    assert load_index_corrections() == {"z": "m → n"}


def test_load_manual_mappings_default_path_uses_config_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    parser_dir = tmp_path / "parser"
    parser_dir.mkdir()
    (parser_dir / "manual_mappings.yml").write_text(
        "- from: a\n  to: b\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(loaders_mod, "_CONFIG_ROOT", tmp_path)
    rows = load_manual_mappings()
    assert len(rows) == 1
    assert rows[0].from_text == "a"


def test_load_compiler_config_stub_reads_group_mappings():
    config = load_compiler_config_stub()
    assert isinstance(config.group_mappings, dict)
    assert config.group_mappings  # committed file is non-empty


def _write_parser_fragments(
    tmp_path: Path,
    *,
    parser_config: str,
    ipa_mappings: str = "",
    manual_mappings: str = "[]\n",
    feature_mappings: str = "{}\n",
    corrections: str = "rules: []\n",
) -> Path:
    config_path = tmp_path / "parser_config.yml"
    config_path.write_text(parser_config, encoding="utf-8")
    (tmp_path / "ipa_mappings.yml").write_text(ipa_mappings or "{}\n", encoding="utf-8")
    (tmp_path / "manual_mappings.yml").write_text(manual_mappings, encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text(feature_mappings, encoding="utf-8")
    (tmp_path / "index_corrections.yml").write_text(corrections, encoding="utf-8")
    return config_path


def test_load_yaml_list_rejects_non_list(tmp_path: Path):
    path = tmp_path / "list.yml"
    path.write_text("cat: dog\n", encoding="utf-8")
    with pytest.raises(TypeError, match="list"):
        _load_yaml_list(path)


def test_load_yaml_dict_rejects_non_dict(tmp_path: Path):
    path = tmp_path / "dict.yml"
    path.write_text("[cat, dog]\n", encoding="utf-8")
    with pytest.raises(TypeError, match="dict"):
        _load_yaml_dict(path)


def test_load_manual_mappings_rejects_duplicate_from(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        manual_mappings=("- from: a → b\n  to: a → c\n- from: a → b\n  to: a → d\n"),
    )
    with pytest.raises(ValueError, match="duplicate"):
        load_parser_config(path)


def test_load_feature_mappings_rejects_unknown_kind(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        feature_mappings="bad:\n  mapping_kind: unknown\n  asca_target: x\n",
    )
    with pytest.raises(ValueError, match="unsupported feature mapping_kind"):
        load_parser_config(path)


def test_load_parser_config_skip_sections_and_rules(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config=(
            "skip_sections:\n"
            '  - id: "37.1.2.4.2"\n'
            '    reason: "bad source"\n'
            "skip_rules:\n"
            "  - id: Pre-Slavic-Vowel-Changes-i\n"
            '    reason: "structural hold-out"\n'
        ),
    )
    config = load_parser_config(path)
    assert config.skip_sections == [SkipSection(id="37.1.2.4.2", reason="bad source")]
    assert config.skip_rules == [
        SkipRule(id="Pre-Slavic-Vowel-Changes-i", reason="structural hold-out")
    ]


def test_load_ipa_mappings_string_form(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        ipa_mappings="ḱ: kʲ\n",
    )
    config = load_parser_config(path)
    assert config.ipa_mappings[0].ipa_target == "kʲ"


def test_load_ipa_mappings_dict_form(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        ipa_mappings=("ḱ:\n  ipa_target: kʲ\n  confidence: high\n  notes: test-note\n"),
    )
    row = load_parser_config(path).ipa_mappings[0]
    assert row.ipa_target == "kʲ"
    assert row.confidence == "high"
    assert row.notes == "test-note"


def test_load_corrections_empty_when_rules_not_list(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        corrections="rules: not-a-list\n",
    )
    assert load_parser_config(path).corrections == {}


def test_load_corrections_skips_blank_content(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        corrections=(
            "rules:\n"
            "  - rule:\n      id: empty\n      content: '  '\n"
            "  - rule:\n      id: ok\n      content: a → b\n"
        ),
    )
    assert load_parser_config(path).corrections == {"ok": "a → b"}


def test_load_corrections_skips_invalid_entries(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        corrections=(
            "rules:\n"
            "  - rule:\n"
            "      id: good\n"
            "      content: a → b\n"
            "  - rule: not-a-dict\n"
            "  - not-a-dict\n"
        ),
    )
    assert load_parser_config(path).corrections == {"good": "a → b"}


def test_load_index_corrections_from_parser_config_parent(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        corrections=("rules:\n  - rule:\n      id: x\n      content: p → q\n"),
    )
    assert load_index_corrections(path) == {"x": "p → q"}


def test_load_parser_config_series_expansions_error(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="series_expansions:\n  Hₓ: not-a-list\n",
    )
    with pytest.raises(ValueError, match="series_expansions"):
        load_parser_config(path)


def test_load_manual_mappings_comment_and_missing_files(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        manual_mappings="- from: foo\n  comment: true\n",
    )
    config = load_parser_config(path)
    assert config.manual_mappings == [
        ManualMapping(from_text="foo", to_text=" ; foo", reason="comment"),
    ]
    (tmp_path / "manual_mappings.yml").unlink()
    assert load_parser_config(path).manual_mappings == []


def test_config_root_points_at_repo_config():
    assert config_root().name == "config"
    assert (config_root() / "parser" / "parser_config.yml").is_file()


def test_load_parser_config_tolerates_bad_manual_mapping_rows(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="{}",
        manual_mappings="- from: ok\n  to: x\n- not-a-mapping\n",
    )
    config = load_parser_config(path)
    assert len(config.manual_mappings) == 1


def test_load_parser_config_missing_optional_fragment_files(tmp_path: Path):
    path = _write_parser_fragments(tmp_path, parser_config="{}")
    (tmp_path / "ipa_mappings.yml").unlink()
    (tmp_path / "feature_mappings.yml").unlink()
    (tmp_path / "index_corrections.yml").unlink()
    config = load_parser_config(path)
    assert config.ipa_mappings == ()
    assert config.feature_mappings == {}
    assert config.corrections == {}


def test_load_index_corrections_missing_file(tmp_path: Path):
    missing = tmp_path / "index_corrections.yml"
    assert load_index_corrections(missing) == {}


def test_load_compiler_config_stub_group_mapping_string_form(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("S: P\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("x: not-a-dict\n", encoding="utf-8")
    config = load_compiler_config_stub(compiler_path)
    assert config.group_mappings == {"S": "P"}
    assert config.feature_mappings == {}


def test_load_compiler_config_stub_group_mapping_dict_form(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("S:\n  mapping: P\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("{}\n", encoding="utf-8")
    assert load_compiler_config_stub(compiler_path).group_mappings == {"S": "P"}


def test_load_compiler_config_stub_series_section_mappings(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text(
        "series_mappings:\n"
        "  global:\n    s: S\n"
        "  sections:\n"
        "    - section: sec1\n"
        "      t: T\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config_stub(compiler_path)
    assert config.series_mappings_global == {"s": "S"}
    assert config.series_mappings_sections == {"sec1": {"t": "T"}}


def test_load_compiler_config_stub_ignores_invalid_series_blocks(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text("series_mappings: []\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config_stub(compiler_path)
    assert config.series_mappings_global == {}
    assert config.series_mappings_sections == {}


def test_manual_mapping_count_validator_preserves_explicit_count():
    row = ManualMapping(from_text="a", to_text="b", count=3)
    assert row.count == 3


def test_parser_config_skip_validators_reject_bad_shapes(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="skip_sections: not-a-list\n",
    )
    with pytest.raises(ValueError, match="skip_sections"):
        load_parser_config(path)


def test_load_compiler_config_stub_from_tmp_path(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text(
        "sample_sporadic: false\nseries_mappings:\n  global:\n    s: S\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("C: K\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config_stub(compiler_path)
    assert config.group_mappings == {"C": "K"}
    assert config.sample_sporadic is False
    assert config.series_mappings_global == {"s": "S"}

"""Tests for scripts-only YAML config loaders (ticket 101)."""

from pathlib import Path

from conlanger.scripts.config_loaders import (
    compiler_config_for_compile,
    load_compiler_config,
)


def test_load_group_mappings_from_yaml(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text(
        "S:\n  mapping: P\n  comment: plosive\n",
        encoding="utf-8",
    )
    (tmp_path / "feature_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(compiler_path)
    assert config.group_mappings == {"S": "P"}


def test_load_compiler_config_reads_feature_mappings(tmp_path: Path):
    compiler_path = tmp_path / "compiler_config.yml"
    compiler_path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text(
        "closed:\n  mapping_kind: rename\n  asca_target: hi\n  confidence: high\n",
        encoding="utf-8",
    )
    config = load_compiler_config(compiler_path)
    assert "closed" in config.feature_mappings
    assert config.feature_mappings["closed"].asca_target == "hi"


def test_section_row_beats_global_on_longest_prefix(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text(
        "series_mappings:\n"
        "  global:\n"
        "    h₁: h\n"
        "    s₁: ʃ\n"
        "  sections:\n"
        "    - section: '17'\n"
        "      h₁: ɦ\n"
        "    - section: '17.10'\n"
        "      h₁: ʔ\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.lookup_series_mapping("17.10.1", "h₁") == "ʔ"
    assert config.lookup_series_mapping("17.2", "h₁") == "ɦ"
    assert config.lookup_series_mapping("6.1", "h₁") == "h"
    assert config.lookup_series_mapping("17.10", "s₁") == "ʃ"
    assert config.lookup_series_mapping("17.10", "s₂") is None


def test_load_compiler_config_null_position_templates_uses_defaults(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text("position_templates: null\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.position_templates.near == "_,{v}"
    assert config.position_templates.adjacent_to == "_,{v}"
    assert config.position_templates.in_ == "{v}"


def test_load_compiler_config_merges_partial_position_templates(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text(
        "position_templates:\n  near: 'near_{v}'\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.position_templates.near == "near_{v}"
    assert config.position_templates.adjacent_to == "_,{v}"
    assert config.position_templates.in_ == "{v}"


def test_load_compiler_config_absent_scalars_use_model_defaults(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.sample_sporadic is True
    assert config.sample_dialect is True
    assert config.seed is None


def test_load_default_asca_compiler_profile():
    config = load_compiler_config()
    assert config.sample_sporadic is False
    assert config.sample_dialect is False
    assert config.seed == 0
    assert "dental" in config.feature_mappings
    assert "voiced" not in config.feature_mappings


def test_apply_compiler_config_cli_overrides_win_over_yaml(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text(
        "seed: 0\nsample_sporadic: false\nsample_dialect: false\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = compiler_config_for_compile(
        path,
        sample_sporadic=True,
        seed=99,
    )
    assert config.sample_sporadic is True
    assert config.sample_dialect is False
    assert config.seed == 99


def test_load_compiler_config_skips_malformed_section_rows(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text(
        "series_mappings:\n"
        "  global:\n"
        "    h₁: h\n"
        "  sections:\n"
        "    - not-a-map\n"
        "    - h₁: ʔ\n"
        "    - section: '17.10'\n"
        "      h₁: ʔ\n",
        encoding="utf-8",
    )
    (tmp_path / "group_mappings.yml").write_text("{}\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.lookup_series_mapping("17.10", "h₁") == "ʔ"
    assert config.lookup_series_mapping("1", "h₁") == "h"


def test_load_compiler_config_string_group_and_non_dict_feature_rows(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text("series_mappings:\n  global: {}\n", encoding="utf-8")
    (tmp_path / "group_mappings.yml").write_text("S: P\n", encoding="utf-8")
    (tmp_path / "feature_mappings.yml").write_text("x: not-a-dict\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.group_mappings == {"S": "P"}
    assert config.feature_mappings == {}


def test_load_compiler_config_ignores_non_dict_series_mappings(tmp_path: Path):
    path = tmp_path / "compiler_config.yml"
    path.write_text("series_mappings: []\n", encoding="utf-8")
    config = load_compiler_config(path)
    assert config.series_mappings_global == {}
    assert config.series_mappings_sections == {}

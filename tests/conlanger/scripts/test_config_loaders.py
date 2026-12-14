"""Tests for scripts-only YAML config loaders (ticket 101)."""

from pathlib import Path

import pytest

from conlanger.ingest.models.mappings import (
    IpaMapping,
    ManualMapping,
    ParserConfig,
    SkipRule,
    SkipSection,
)
from conlanger.scripts.config_loaders import (
    _load_yaml_dict,
    _load_yaml_list,
    compiler_config_for_compile,
    load_compiler_config,
    load_parser_config,
)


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


def test_load_yaml_list(tmp_path: Path):
    path = tmp_path / "list.yml"
    path.write_text("cat: dog\n", encoding="utf-8")
    with pytest.raises(TypeError, match="Data is not the expected type: list"):
        print("list", _load_yaml_list(path))
        _load_yaml_list(path)


def test_load_yaml_dict(tmp_path: Path):
    path = tmp_path / "dict.yml"
    path.write_text("[cat, dog]\n", encoding="utf-8")
    with pytest.raises(TypeError, match="Data is not the expected type: dict"):
        print("dict", _load_yaml_dict(path))
        _load_yaml_dict(path)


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


def test_load_parser_config_high_only_override(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence:\n    - high\n",
    )
    config = load_parser_config(path)
    assert config.ipa_mappings_confidence == frozenset({"high"})


@pytest.mark.parametrize(
    ("yaml_content, error_message, error_type"),
    [
        (
            "series_expansions:\n  Hₓ: not-a-list\n",
            "series_expansions must be a dict of series expansion objects",
            ValueError,
        ),
        (
            "skip_sections: [not-a-mapping]\n",
            "SkipSection",
            TypeError,
        ),
        (
            "skip_rules: [not-a-mapping]\n",
            "SkipRule",
            TypeError,
        ),
    ],
)
def test_load_parser_config_errors(
    yaml_content: str,
    error_message: str,
    error_type: Exception,
    tmp_path: Path,
):
    path = _write_parser_fragments(
        tmp_path,
        parser_config=yaml_content,
    )
    with pytest.raises(error_type, match=error_message):
        load_parser_config(path)


def test_load_parser_config_omitted_confidence_is_empty(tmp_path: Path):
    path = _write_parser_fragments(tmp_path, parser_config="{}")
    config = load_parser_config(path)
    assert config.ipa_mappings_confidence == frozenset()


def test_load_parser_config_skip_sections(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config=(
            'skip_sections:\n  - id: "37.1.2.4.2"\n    reason: "bad source"\n'
        ),
    )
    config = load_parser_config(path)
    assert config.skip_sections == [SkipSection(id="37.1.2.4.2", reason="bad source")]


def test_load_parser_config_section_mappings(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config=(
            "section_mappings:\n"
            '  "10.1":\n'
            '    "*D": "D"\n'
            '    "*R": "R"\n'
            '    "*T": "T"\n'
        ),
    )
    config = load_parser_config(path)
    assert config.section_mappings_sections == {
        "10.1": {"*D": "D", "*R": "R", "*T": "T"},
    }


def test_load_parser_config_section_mappings_empty_or_absent(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
    )
    config = load_parser_config(path)
    assert config.section_mappings_sections == {}


def test_load_parser_config_skip_rules(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config=(
            "skip_rules:\n"
            "  - id: Pre-Slavic-Vowel-Changes-i\n"
            '    reason: "structural hold-out"\n'
        ),
    )
    config = load_parser_config(path)
    assert config.skip_rules == [
        SkipRule(id="Pre-Slavic-Vowel-Changes-i", reason="structural hold-out")
    ]


def test_resolved_ipa_mappings_high_only_config_excludes_medium(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence:\n    - high\n",
        ipa_mappings=(
            "ḱ:\n  ipa_target: kʲ\n  confidence: high\n"
            "è:\n  ipa_target: ɛ\n  confidence: high\n"
            "é:\n  ipa_target: e\n  confidence: medium\n"
        ),
    )
    config = load_parser_config(path)
    mappings = config.resolved_ipa_mappings()
    assert mappings["ḱ"] == "kʲ"
    assert mappings["è"] == "ɛ"
    assert "é" not in mappings


def test_resolved_ipa_mappings_none_confidence_includes_all(tmp_path: Path):
    config = ParserConfig(
        ipa_mappings=(
            IpaMapping(index_feature="ḱ", ipa_target="kʲ", confidence="high"),
            IpaMapping(index_feature="é", ipa_target="e", confidence="medium"),
            IpaMapping(index_feature="x", ipa_target="", confidence="low"),
        ),
        ipa_mappings_confidence=frozenset(),
    )
    mappings = config.resolved_ipa_mappings()
    assert mappings == {"ḱ": "kʲ", "é": "e"}


def test_load_ipa_mappings_returns_empty_when_file_missing(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
    )
    (tmp_path / "ipa_mappings.yml").unlink()
    config = load_parser_config(path)
    assert config.ipa_mappings == ()


def test_load_manual_mappings_returns_empty_when_file_missing(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
    )
    (tmp_path / "manual_mappings.yml").unlink()
    config = load_parser_config(path)
    assert config.manual_mappings == []


def test_load_manual_mappings_rejects_duplicate_from(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        manual_mappings=("- from: a → b\n  to: a → c\n- from: a → b\n  to: a → d\n"),
    )
    with pytest.raises(ValueError, match="duplicate"):
        load_parser_config(path)


def test_load_manual_mappings_preserves_use_regex(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        manual_mappings="- from: foo\n  to: bar\n  use_regex: true\n",
    )
    config = load_parser_config(path)
    assert config.manual_mappings == [
        ManualMapping(from_text="foo", to_text="bar", use_regex=True),
    ]


def test_load_manual_mappings_handles_targets_list(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        manual_mappings="- targets:\n    - a → b\n    - b → a\n  to: a → c\n",
    )
    config = load_parser_config(path)
    assert config.manual_mappings == [
        ManualMapping(from_text="a → b", to_text="a → c", use_regex=False),
        ManualMapping(from_text="b → a", to_text="a → c", use_regex=False),
    ]


def test_load_manual_mappings_handles_comment(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        manual_mappings="- from: foo\n  comment: true\n",
    )
    config = load_parser_config(path)
    assert config.manual_mappings == [
        ManualMapping(from_text="foo", to_text=" ; foo", reason="comment"),
    ]


@pytest.mark.parametrize(
    ("yaml_content"),
    [
        pytest.param("rules:\n  - rule: not-a-dict\n", id="non_dict_rule_block"),
        pytest.param(
            "rules:\n  - rule:\n      content: a → b\n      reason: no id\n",
            id="entry_without_id",
        ),
        pytest.param(
            (
                "rules:\n"
                "  - rule:\n"
                "      id: blank\n"
                "      content: '   '\n"
                "      reason: skip\n"
            ),
            id="whitespace_only_content",
        ),
        pytest.param("rules: not-a-list\n", id="rules_not_a_list"),
        pytest.param("rules:\n  - not-a-dict\n", id="non_dict_entry"),
    ],
)
def test_load_corrections_returns_empty(yaml_content: str, tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        corrections=yaml_content,
    )
    config = load_parser_config(path)
    assert config.corrections == {}


def test_load_corrections_missing_file(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
    )
    (tmp_path / "index_corrections.yml").unlink()
    config = load_parser_config(path)
    assert config.corrections == {}


def test_load_corrections_skips_empty_content(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        corrections=(
            "rules:\n"
            "  - rule:\n"
            "      id: good\n"
            "      content: a → b\n"
            "      reason: ok\n"
            "  - rule:\n"
            "      id: empty\n"
            "      content:\n"
            "      reason: skip\n"
        ),
    )
    config = load_parser_config(path)
    assert config.corrections == {"good": "a → b"}


def test_load_corrections_reads_rules_list_schema(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        corrections=(
            "rules:\n"
            "  - rule:\n"
            "      id: Test-id\n"
            "      content: x → y\n"
            "      reason: author note\n"
        ),
    )
    config = load_parser_config(path)
    assert config.corrections == {"Test-id": "x → y"}


def test_load_corrections_skips_malformed_entries(tmp_path: Path):
    path = _write_parser_fragments(
        tmp_path,
        parser_config="ipa_mappings_confidence: [high]\n",
        corrections=(
            "rules:\n  - not-a-rule\n  - rule:\n      id: ok\n      content: a → b\n"
        ),
    )
    config = load_parser_config(path)
    assert config.corrections == {"ok": "a → b"}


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

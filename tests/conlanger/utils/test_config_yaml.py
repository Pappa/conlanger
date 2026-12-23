"""Tests for the YAML readers shared by the config loaders."""

from __future__ import annotations

from pathlib import Path

import pytest

from conlanger.utils.config_yaml import load_feature_mappings, load_yaml_dict


def test_load_yaml_dict_rejects_non_dict(tmp_path: Path):
    path = tmp_path / "dict.yml"
    path.write_text("[cat, dog]\n", encoding="utf-8")
    with pytest.raises(TypeError, match="Data is not the expected type: dict"):
        load_yaml_dict(path)


def test_load_yaml_dict_empty_file_is_empty_mapping(tmp_path: Path):
    path = tmp_path / "empty.yml"
    path.write_text("", encoding="utf-8")
    assert load_yaml_dict(path) == {}


def test_load_feature_mappings_missing_file_is_empty(tmp_path: Path):
    assert load_feature_mappings(tmp_path / "missing.yml") == {}

"""YAML readers shared by the parse-time and compile-time config loaders."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from conlanger.utils.mappings import FeatureMapping

_SUPPORTED_FEATURE_MAPPING_KINDS = frozenset(
    {"rename", "rename_invert", "rename_polarity", "bundle", "tone"}
)


def load_yaml_dict(path: Path) -> dict[str, Any]:
    """Load a YAML mapping; an empty file is an empty mapping."""
    loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(loaded, dict):
        raise TypeError("Data is not the expected type: dict")
    return loaded


def load_feature_mappings(path: Path) -> dict[str, FeatureMapping]:
    """Load ``feature_mappings.yml``; a missing file is an empty mapping."""
    if not path.is_file():
        return {}
    raw = load_yaml_dict(path)
    out: dict[str, FeatureMapping] = {}
    for index_feature, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        kind = str(entry.get("mapping_kind", "")).strip()
        if kind not in _SUPPORTED_FEATURE_MAPPING_KINDS:
            raise ValueError(
                f"unsupported feature mapping_kind {kind!r} for "
                f"{index_feature!r} (supported: rename, rename_invert, "
                f"rename_polarity, bundle, tone)"
            )
        out[str(index_feature)] = FeatureMapping(
            index_feature=str(index_feature),
            mapping_kind=kind,
            asca_target=str(entry.get("asca_target", "")),
            host=str(entry.get("host", "")),
            confidence=str(entry.get("confidence", "")),
            notes=str(entry.get("notes", "")),
        )
    return out

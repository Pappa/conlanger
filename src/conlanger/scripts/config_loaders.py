"""YAML config loaders for operator settings under ``config/`` (scripts-only I/O)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from conlanger.compile.models.config import CompilerConfig
from conlanger.utils.config_yaml import load_feature_mappings, load_yaml_dict

_REPO_ROOT = Path(__file__).resolve().parents[3]
_CONFIG_ROOT = _REPO_ROOT / "config"

_DEFAULT_COMPILER_CONFIG = _CONFIG_ROOT / "compile" / "asca" / "compiler_config.yml"


def _load_group_mappings(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    raw = load_yaml_dict(path)
    out: dict[str, str] = {}
    for grouping, entry in raw.items():
        if isinstance(entry, str):
            out[str(grouping)] = entry
        elif isinstance(entry, dict):
            out[str(grouping)] = str(entry.get("mapping", ""))
    return out


def _load_compiler_series(
    raw: dict[str, Any],
) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    if not isinstance(raw, dict):
        return {}, {}
    series = raw.get("series_mappings", {})
    if not isinstance(series, dict):
        return {}, {}
    raw_global = series.get("global", {})
    global_map = (
        {str(token): str(target) for token, target in raw_global.items()}
        if isinstance(raw_global, dict)
        else {}
    )
    sections: dict[str, dict[str, str]] = {}
    for entry in series.get("sections") or []:
        if not isinstance(entry, dict) or entry.get("section") is None:
            continue
        section_key = str(entry["section"])
        token_map = {
            str(token): str(target)
            for token, target in entry.items()
            if token != "section"
        }
        sections[section_key] = token_map
    return global_map, sections


def apply_compiler_config_cli_overrides(
    config: CompilerConfig,
    *,
    sample_sporadic: bool | None = None,
    sample_dialect: bool | None = None,
    sample_alternatives: bool | None = None,
    seed: int | None = None,
) -> CompilerConfig:
    """Apply CLI scalar overrides on top of a loaded ``CompilerConfig``."""
    updates: dict[str, Any] = {}
    if sample_sporadic is not None:
        updates["sample_sporadic"] = sample_sporadic
    if sample_dialect is not None:
        updates["sample_dialect"] = sample_dialect
    if sample_alternatives is not None:
        updates["sample_alternatives"] = sample_alternatives
    if seed is not None:
        updates["seed"] = seed
    if not updates:
        return config
    return config.model_copy(update=updates)


def compiler_config_for_compile(
    path: Path | None = None,
    *,
    sample_sporadic: bool | None = None,
    sample_dialect: bool | None = None,
    sample_alternatives: bool | None = None,
    seed: int | None = None,
) -> CompilerConfig:
    """Build ``CompilerConfig`` for ``compile_rules`` with optional CLI scalar overrides.

    When ``path`` is omitted, uses Pydantic class defaults only (no YAML load).
    """
    config = CompilerConfig() if path is None else load_compiler_config(path)
    return apply_compiler_config_cli_overrides(
        config,
        sample_sporadic=sample_sporadic,
        sample_dialect=sample_dialect,
        sample_alternatives=sample_alternatives,
        seed=seed,
    )


def load_compiler_config(path: Path | None = None) -> CompilerConfig:
    """Load ``CompilerConfig`` from ``config/compile/asca/`` YAML fragments.

    Scalar keys present in the compiler YAML override ``CompilerConfig`` class
    defaults; absent keys keep those defaults (not implicit ``false``).
    """
    config_root = (
        _CONFIG_ROOT / "compile" / "asca" if path is None else Path(path).parent
    )
    compiler_yaml = _DEFAULT_COMPILER_CONFIG if path is None else Path(path)

    raw = load_yaml_dict(compiler_yaml)
    global_map, sections = _load_compiler_series(raw)
    group_path = config_root / "group_mappings.yml"
    feature_path = config_root / "feature_mappings.yml"

    payload: dict[str, Any] = {
        "group_mappings": _load_group_mappings(group_path),
        "feature_mappings": load_feature_mappings(feature_path),
        "series_mappings_global": global_map,
        "series_mappings_sections": sections,
    }
    for key in (
        "sample_sporadic",
        "sample_dialect",
        "sample_alternatives",
        "seed",
        "position_templates",
    ):
        if key in raw:
            payload[key] = raw[key]

    return CompilerConfig.model_validate(payload)

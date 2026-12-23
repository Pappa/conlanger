"""Load shared ``config/`` YAML without ``compile`` imports."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from conlanger.structured.config.models import (
    IpaMapping,
    ManualMapping,
    ParserConfig,
)
from conlanger.utils.config_yaml import load_feature_mappings, load_yaml_dict

_REPO_ROOT = Path(__file__).resolve().parents[4]
_CONFIG_ROOT = _REPO_ROOT / "config"

_DEFAULT_PARSER_CONFIG = _CONFIG_ROOT / "parser" / "parser_config.yml"


def config_root() -> Path:
    """Repository ``config/`` directory."""
    return _CONFIG_ROOT


def _load_yaml_list(path: Path) -> list[dict[str, Any]]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(loaded, list):
        raise TypeError("Data is not the expected type: list")
    return loaded


def load_index_corrections(path: Path | None = None) -> dict[str, str]:
    """Load per-rule correction lines from ``index_corrections.yml``.

    Neutral reader for validate inventory summaries (no ``load_parser_config``).
    """
    if path is None:
        corrections_path = _CONFIG_ROOT / "parser" / "index_corrections.yml"
    else:
        path = Path(path)
        corrections_path = (
            path
            if path.name == "index_corrections.yml"
            else path.parent / "index_corrections.yml"
        )
    return _load_corrections(corrections_path)


def _load_manual_mappings(path: Path) -> list[ManualMapping]:
    if not path.is_file():
        return []
    raw = _load_yaml_list(path)
    seen: set[str] = set()
    out: list[ManualMapping] = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        targets: list[str] = [str(target) for target in entry.get("targets", [])] or [
            str(entry.get("from", ""))
        ]
        for target in targets:
            if target in seen:
                raise ValueError(f"duplicate manual mapping target: {target!r}")
            seen.add(target)

            count = entry.get("count", None)
            comment = entry.get("comment", False)
            reason = str(entry.get("reason", "comment" if comment else ""))
            to_text = str(entry.get("to", ""))

            if not to_text and comment:
                to_text = f" ; {target.lstrip()}"

            out.append(
                ManualMapping(
                    from_text=target,
                    to_text=to_text,
                    reason=reason,
                    use_regex=bool(entry.get("use_regex", False)),
                    count=int(count) if count is not None else None,
                )
            )
    return out


def _load_ipa_mappings(path: Path) -> tuple[IpaMapping, ...]:
    if not path.is_file():
        return ()
    raw = load_yaml_dict(path)
    out: list[IpaMapping] = []
    for index_feature, entry in raw.items():
        if isinstance(entry, str):
            out.append(IpaMapping(index_feature=str(index_feature), ipa_target=entry))
        elif isinstance(entry, dict):
            out.append(
                IpaMapping(
                    index_feature=str(index_feature),
                    ipa_target=str(entry.get("ipa_target", "")),
                    confidence=entry.get("confidence", None),
                    notes=str(entry.get("notes", "")),
                )
            )
    return tuple(out)


def _load_corrections(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    raw = load_yaml_dict(path)
    rules_list = raw.get("rules")
    if not isinstance(rules_list, list):
        return {}
    out: dict[str, str] = {}
    for entry in rules_list:
        if not isinstance(entry, dict):
            continue
        rule = entry.get("rule")
        if not isinstance(rule, dict):
            continue
        rule_id = rule.get("id")
        content = rule.get("content")
        if rule_id is None or content is None:
            continue
        content_str = str(content).strip()
        if not content_str:
            continue
        out[str(rule_id)] = content_str
    return out


def load_parser_config(path: Path | None = None) -> ParserConfig:
    """Load parse-time config from ``config/parser/`` YAML fragments."""
    parser_root = _CONFIG_ROOT / "parser" if path is None else Path(path).parent
    parser_yaml = _DEFAULT_PARSER_CONFIG if path is None else Path(path)

    raw = load_yaml_dict(parser_yaml)

    return ParserConfig(
        manual_mappings=_load_manual_mappings(parser_root / "manual_mappings.yml"),
        ipa_mappings=_load_ipa_mappings(parser_root / "ipa_mappings.yml"),
        ipa_mappings_confidence=frozenset(raw.get("ipa_mappings_confidence", [])),
        feature_mappings=load_feature_mappings(parser_root / "feature_mappings.yml"),
        corrections=_load_corrections(parser_root / "index_corrections.yml"),
        series_expansions=raw.get("series_expansions", {}),
        section_mappings_sections=raw.get("section_mappings", {}),
        skip_sections=raw.get("skip_sections", []),
        skip_rules=raw.get("skip_rules", []),
    )

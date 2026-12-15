"""Rendered legacy fields match committed legacy YAML for Tier-1 goldens."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from conlanger.structured.io import load_structured_index
from conlanger.structured.render.legacy_strings import render_legacy_rule_fields
from tests.conlanger.structured.parse.test_surface_parse_golden import GOLDEN_RULE_IDS

_LEGACY_YAML = Path("data/diachronica/index_diachronica.yml")
_STRUCTURED_YAML = Path("data/diachronica/index_diachronica_structured.yml")


def _legacy_rules() -> dict[str, dict]:
    document = yaml.safe_load(_LEGACY_YAML.read_text(encoding="utf-8"))
    return {
        rule["rule_id"]: rule
        for section in document["sections"]
        for rule in section.get("rules") or []
        if rule.get("rule_id")
    }


def _structured_rules() -> dict[str, object]:
    document = load_structured_index(_STRUCTURED_YAML.read_text(encoding="utf-8"))
    out: dict[str, object] = {}
    for section in document.sections:
        for rule in section.rules or []:
            if rule.rule_id:
                out[rule.rule_id] = rule
    return out


@pytest.mark.parametrize("rule_id", GOLDEN_RULE_IDS)
def test_tier1_golden_render_matches_legacy_parse_output(rule_id: str) -> None:
    legacy = _legacy_rules()[rule_id]
    structured = _structured_rules()[rule_id]
    rendered = render_legacy_rule_fields(structured)  # type: ignore[arg-type]
    assert rendered["stages"] == legacy.get("stages")
    assert rendered["env"] == legacy.get("env")
    assert rendered["exception"] == legacy.get("exception")

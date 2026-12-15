"""Shared structured-test fixture paths (small corpus slices, not full Index Diachronica)."""

from __future__ import annotations

import pytest
import yaml

from conlanger.structured.io import load_structured_index
from tests.conlanger.structured_fixture_paths import (
    RENDER_GOLDEN_SLICE_LEGACY_YAML,
    RENDER_GOLDEN_SLICE_STRUCTURED_YAML,
    SURFACE_PARSE_GOLDEN_RULES_YAML,
)


@pytest.fixture(scope="session")
def render_golden_slice_legacy_rules() -> dict[str, dict]:
    document = yaml.safe_load(
        RENDER_GOLDEN_SLICE_LEGACY_YAML.read_text(encoding="utf-8")
    )
    return {
        rule["rule_id"]: rule
        for section in document["sections"]
        for rule in section.get("rules") or []
        if rule.get("rule_id")
    }


@pytest.fixture(scope="session")
def render_golden_slice_structured_rules():
    document = load_structured_index(
        RENDER_GOLDEN_SLICE_STRUCTURED_YAML.read_text(encoding="utf-8")
    )
    out = {}
    for section in document.sections:
        for rule in section.rules or []:
            if rule.rule_id:
                out[rule.rule_id] = rule
    return out


@pytest.fixture(scope="session")
def surface_parse_golden_raw_by_rule_id() -> dict[str, str]:
    payload = yaml.safe_load(
        SURFACE_PARSE_GOLDEN_RULES_YAML.read_text(encoding="utf-8")
    )
    return {row["rule_id"]: row["raw"] for row in payload["rules"]}

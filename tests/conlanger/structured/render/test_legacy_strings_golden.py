"""Rendered legacy fields match legacy YAML oracle for golden render slice."""

from __future__ import annotations

import pytest

from conlanger.structured.render.legacy_strings import render_legacy_rule_fields
from tests.conlanger.structured.parse.test_surface_parse_golden import GOLDEN_RULE_IDS


@pytest.mark.parametrize("rule_id", GOLDEN_RULE_IDS)
def test_golden_render_matches_legacy_parse_output(
    rule_id: str,
    render_golden_slice_legacy_rules: dict[str, dict],
    render_golden_slice_structured_rules: dict,
) -> None:
    legacy = render_golden_slice_legacy_rules[rule_id]
    structured = render_golden_slice_structured_rules[rule_id]
    rendered = render_legacy_rule_fields(structured)
    assert rendered["stages"] == legacy.get("stages")
    assert rendered["env"] == legacy.get("env")
    assert rendered["exception"] == legacy.get("exception")

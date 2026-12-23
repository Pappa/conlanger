"""Rendered fields match the ``strings`` golden for the render slice."""

from __future__ import annotations

import pytest

from conlanger.parse.render.strings import render_rule_fields
from tests.conlanger.parse.test_surface_parse_golden import GOLDEN_RULE_IDS


@pytest.mark.parametrize("rule_id", GOLDEN_RULE_IDS)
def test_golden_render_matches_expected_fields(
    rule_id: str,
    render_golden_slice_strings_rules: dict[str, dict],
    render_golden_slice_index_rules: dict,
) -> None:
    expected = render_golden_slice_strings_rules[rule_id]
    index_rule = render_golden_slice_index_rules[rule_id]
    rendered = render_rule_fields(index_rule)
    assert rendered["stages"] == expected.get("stages")
    assert rendered["env"] == expected.get("env")
    assert rendered["exception"] == expected.get("exception")

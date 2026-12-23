"""Tests for ``conlanger.compile.compiled_index_rules``."""

from __future__ import annotations

from conlanger.compile.compiled_index_rules import iter_compiled_index_rules


def test_iter_compiled_index_rules_skips_section_status():
    doc = {
        "sections": [
            {"index": "9", "section": "Skip", "status": "skipped", "rules": []},
            {
                "index": "1",
                "section": "A",
                "rules": [{"stages": ["a", "b"], "rule_id": "r0"}],
            },
        ]
    }
    bundles = iter_compiled_index_rules(doc)
    assert len(bundles) == 1
    assert bundles[0].rule_id == "r0"

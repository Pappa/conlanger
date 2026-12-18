"""Tests for loading structured YAML as a legacy-shaped index document."""

from __future__ import annotations

from conlanger.structured.legacy_document import load_legacy_document
from tests.conlanger.structured_fixture_paths import RENDER_GOLDEN_SLICE_STRUCTURED_YAML


def _rules_by_id(document: dict) -> dict[str, dict]:
    return {
        rule["rule_id"]: rule
        for section in document["sections"]
        for rule in section.get("rules") or []
    }


def test_load_legacy_document_renders_string_stages_and_contexts(
    render_golden_slice_legacy_rules: dict[str, dict],
) -> None:
    document = load_legacy_document(RENDER_GOLDEN_SLICE_STRUCTURED_YAML)

    rules = _rules_by_id(document)
    assert document["name"] == "Index Diachronica"
    assert rules["Proto-Omotic-t"]["stages"] == ["t", "∅"]
    assert rules["Proto-Omotic-t"]["env"] == "_s#"
    assert rules["Proto-Omotic-dʒ"]["stages"] == ["dʒ", "tʃ", "ʃ"]
    assert set(rules) == set(render_golden_slice_legacy_rules)

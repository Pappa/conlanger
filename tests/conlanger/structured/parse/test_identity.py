from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.parse.identity import (
    collect_legacy_identities,
    collect_structured_identities,
    compare_rule_identities,
)


def test_compare_rule_identities_detects_raw_mismatch():
    legacy = {
        "a": collect_legacy_identities(
            {
                "sections": [
                    {
                        "index": "1",
                        "section": "Sec",
                        "rules": [{"rule_id": "a", "raw": "x", "source": "f:1"}],
                    }
                ]
            }
        )["a"]
    }
    structured = collect_structured_identities(
        StructuredIndex(
            name="Index Diachronica",
            sections=[
                StructuredSection(
                    index="1",
                    section="Sec",
                    rules=[
                        StructuredRule(rule_id="a", raw="y", source="f:1"),
                    ],
                )
            ],
        )
    )
    mismatches = compare_rule_identities({"a": legacy["a"]}, structured)
    assert len(mismatches) == 1
    assert mismatches[0].field == "raw"


def test_collect_legacy_identities_skips_rules_without_id():
    rows = collect_legacy_identities(
        {
            "sections": [
                {
                    "index": "1",
                    "section": "Sec",
                    "rules": [{"raw": "orphan", "source": "f:1"}],
                }
            ]
        }
    )
    assert rows == {}


def test_compare_rule_identities_detects_presence_gaps():
    legacy_only = collect_legacy_identities(
        {
            "sections": [
                {
                    "index": "1",
                    "section": "Sec",
                    "rules": [{"rule_id": "legacy-only", "raw": "x", "source": "f:1"}],
                }
            ]
        }
    )
    structured_only = collect_structured_identities(
        StructuredIndex(
            name="Index Diachronica",
            sections=[
                StructuredSection(
                    index="2",
                    section="Other",
                    rules=[
                        StructuredRule(
                            rule_id="structured-only", raw="y", source="f:2"
                        ),
                    ],
                )
            ],
        )
    )
    mismatches = compare_rule_identities(legacy_only, structured_only)
    fields = {(m.rule_id, m.field, m.legacy, m.structured) for m in mismatches}
    assert fields == {
        ("legacy-only", "presence", "present", "missing"),
        ("structured-only", "presence", "missing", "present"),
    }

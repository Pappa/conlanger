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

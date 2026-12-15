from conlanger.structured.config.models import ParserConfig
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.parse.html_source import write_structured_parse_diagnostics
from conlanger.structured.parse.models import (
    HtmlParseResult,
    StructuredManualMappingMatch,
)
from conlanger.utils.file_io import MANUAL_MAPPINGS_MATCHED_CSV_NAME


def test_write_structured_parse_diagnostics_emits_manual_mapping_csv(tmp_path):
    result = HtmlParseResult(
        document=StructuredIndex(name="Index Diachronica"),
        manual_mapping_matches=[
            StructuredManualMappingMatch(
                section_index="1",
                section_name="Sec",
                rule_id="r",
                source="f:9",
                from_text="a",
                to_text="b",
            )
        ],
        matched_manual_froms={"a"},
        config=ParserConfig(
            manual_mappings=[{"from_text": "a", "to_text": "b"}],
            corrections={"other": "x → y"},
        ),
    )
    write_structured_parse_diagnostics(result, tmp_path)
    csv_path = tmp_path / MANUAL_MAPPINGS_MATCHED_CSV_NAME
    assert csv_path.is_file()
    assert "from_text" in csv_path.read_text(encoding="utf-8")
    assert result.unmatched_manual_mappings == []
    assert result.unmatched_corrections == ["other"]

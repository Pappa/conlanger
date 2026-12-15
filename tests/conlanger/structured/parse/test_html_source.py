"""Tests for ``conlanger.structured.parse.html_source``."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.config.models import ParserConfig
from conlanger.structured.io import rule_to_structure
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import Stage
from conlanger.structured.parse.html_source import (
    UNPARSED_RULES_CSV_NAME,
    parse_html_tree,
    write_structured_parse_diagnostics,
)
from conlanger.structured.parse.identity import (
    collect_legacy_identities,
    collect_structured_identities,
    compare_rule_identities,
)
from conlanger.structured.parse.models import (
    HtmlParseResult,
    StructuredManualMappingMatch,
    UnparsedRuleDiagnostic,
)
from conlanger.tools.index_io import read_cleaned_index
from conlanger.utils.file_io import MANUAL_MAPPINGS_MATCHED_CSV_NAME
from conlanger.utils.parsing import load_html_document
from tests.conlanger.structured_fixture_paths import (
    RENDER_GOLDEN_SLICE_HTML,
    RENDER_GOLDEN_SLICE_LEGACY_YAML,
)


@pytest.fixture(scope="module")
def render_golden_slice_parse_result():
    config = load_parser_config()
    html_root = load_html_document(RENDER_GOLDEN_SLICE_HTML)
    return parse_html_tree(html_root, config, source_file=RENDER_GOLDEN_SLICE_HTML.name)


def _structured_rules(document: StructuredIndex) -> Iterator[StructuredRule]:
    for section in document.sections:
        yield from section.rules or []


def test_write_structured_parse_diagnostics_emits_manual_mapping_csv(tmp_path) -> None:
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
    result.unparsed_rules.append(
        UnparsedRuleDiagnostic(rule_id="x", section_index="1", reason="blocked:test")
    )
    write_structured_parse_diagnostics(result, tmp_path)
    csv_path = tmp_path / MANUAL_MAPPINGS_MATCHED_CSV_NAME
    assert csv_path.is_file()
    assert (tmp_path / UNPARSED_RULES_CSV_NAME).is_file()
    assert "from_text" in csv_path.read_text(encoding="utf-8")
    assert result.unmatched_manual_mappings == []
    assert result.unmatched_corrections == ["other"]


def test_parse_html_tree_matches_legacy_identity_fields(
    render_golden_slice_parse_result,
) -> None:
    legacy = read_cleaned_index(RENDER_GOLDEN_SLICE_LEGACY_YAML)
    mismatches = compare_rule_identities(
        collect_legacy_identities(legacy),
        collect_structured_identities(render_golden_slice_parse_result.document),
    )
    assert mismatches == []
    assert len(collect_legacy_identities(legacy)) == 11


def test_typed_stages_rule_count_matches_staged_rules(
    render_golden_slice_parse_result,
) -> None:
    staged = sum(
        1
        for rule in _structured_rules(render_golden_slice_parse_result.document)
        if rule.stages
    )
    assert render_golden_slice_parse_result.typed_stages_rule_count == staged


def test_parse_html_tree_skipped_status_matches_legacy(
    render_golden_slice_parse_result,
) -> None:
    legacy = read_cleaned_index(RENDER_GOLDEN_SLICE_LEGACY_YAML)
    legacy_rows = collect_legacy_identities(legacy)
    structured_rows = collect_structured_identities(
        render_golden_slice_parse_result.document
    )
    for rule_id, legacy_row in legacy_rows.items():
        if legacy_row.status != "skipped":
            continue
        assert structured_rows[rule_id].status == "skipped", rule_id


def test_parsed_rules_use_typed_stages_not_legacy_opaque_strings(
    render_golden_slice_parse_result,
) -> None:
    """Legacy index uses one string per stage (e.g. ``dz ʃ tʃ``); structured uses slots."""
    for rule in _structured_rules(render_golden_slice_parse_result.document):
        if not rule.stages:
            continue
        for stage in rule.stages:
            assert isinstance(stage, Stage)
            assert stage.slots
        for stage_value in rule_to_structure(rule)["stages"]:
            if isinstance(stage_value, str) and stage_value.strip():
                assert " " not in stage_value, (
                    f"{rule.rule_id}: legacy-style opaque stage string {stage_value!r}"
                )

"""Tests for ``conlanger.structured.parse.html_source``."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
import yaml
from lxml import html

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.config.models import ManualMapping, ParserConfig
from conlanger.structured.io import rule_to_structure
from conlanger.structured.models.document import StructuredIndex
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import Stage
from conlanger.structured.parse.html_source import (
    UNPARSED_RULES_CSV_NAME,
    parse_html_tree,
    write_structured_parse_diagnostics,
)
from conlanger.structured.parse.models import (
    HtmlParseResult,
    StructuredManualMappingMatch,
    UnparsedRuleDiagnostic,
)
from conlanger.structured.render import render_legacy_rule_fields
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


def test_parse_html_tree_handles_inline_section_variants() -> None:
    """Cover parse branches without loading the full Index Diachronica HTML tree."""
    fragment = """
    <html><body>
      <section id="no-heading"></section>
      <section id="bad-heading"><h2>Introduction</h2></section>
      <section id="main">
        <h2>9.9 Sample section</h2>
        <p class="schg" id="skip-me">a > b</p>
        <p class="schg" id="corrected">unused raw</p>
        <p class="schg" id="prose-only">"Editorial note in quotes."</p>
        <p class="schg" id="bad-surface">({</p>
        <p></p>
        <p>Citation line</p>
        <p>Extra comment</p>
      </section>
    </body></html>
    """
    config = ParserConfig(
        skip_sections=[{"id": "9.9", "reason": "section skipped"}],
        skip_rules=[{"id": "skip-me", "reason": "rule skipped"}],
        corrections={"corrected": "p → q"},
    )
    result = parse_html_tree(
        html.fromstring(fragment), config, source_file="fixture.html"
    )
    sections = {sec.index: sec for sec in result.document.sections}
    assert "9.9" in sections
    section = sections["9.9"]
    assert section.status == "skipped"
    assert section.citation == "Citation line"
    assert section.comments == ["Extra comment"]
    rules = {rule.rule_id: rule for rule in section.rules or []}
    assert rules["skip-me"].status == "skipped"
    assert rules["skip-me"].comment == "rule skipped"
    assert rules["corrected"].raw == "unused raw"
    assert result.matched_correction_ids == {"corrected"}
    assert rules["prose-only"].comment == '"Editorial note in quotes."'
    assert not rules["prose-only"].stages
    assert any(row.rule_id == "bad-surface" for row in result.unparsed_rules)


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


def test_parse_html_tree_keeps_section_and_provenance_fields(
    render_golden_slice_parse_result,
) -> None:
    """Section identity, ``raw``, ``source`` and ``status`` match the golden slice."""

    def identity(index: str, section: str, rule: dict) -> tuple:
        return (
            rule["rule_id"],
            index,
            section,
            rule["raw"],
            rule["source"],
            rule.get("status"),
        )

    golden = yaml.safe_load(RENDER_GOLDEN_SLICE_LEGACY_YAML.read_text(encoding="utf-8"))
    expected = [
        identity(section["index"], section["section"], rule)
        for section in golden["sections"]
        for rule in section.get("rules") or []
    ]
    parsed = [
        identity(section.index, section.section, rule.model_dump())
        for section in render_golden_slice_parse_result.document.sections
        for rule in section.rules or []
    ]
    assert len(expected) == 11
    assert sorted(parsed) == sorted(expected)


def test_typed_stages_rule_count_matches_staged_rules(
    render_golden_slice_parse_result,
) -> None:
    staged = sum(
        1
        for rule in _structured_rules(render_golden_slice_parse_result.document)
        if rule.stages
    )
    assert render_golden_slice_parse_result.typed_stages_rule_count == staged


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


def _parse_section(*lines: str, config: ParserConfig | None = None) -> HtmlParseResult:
    paragraphs = "".join(
        f'<p class="schg" id="r{number}">{line}</p>'
        for number, line in enumerate(lines, start=1)
    )
    fragment = (
        f'<html><body><section id="s"><h2>9.9 Sample</h2>{paragraphs}'
        "</section></body></html>"
    )
    return parse_html_tree(html.fromstring(fragment), config or ParserConfig())


def test_overlays_apply_correction_then_manual_then_section() -> None:
    """The manual mapping only matches corrected text whose ``*D`` is still unmapped."""
    config = ParserConfig(
        corrections={"r1": "*D → mapped"},
        manual_mappings=[ManualMapping(from_text="*D → mapped", to_text="*D → t")],
        section_mappings_sections={"9.9": {"*D": "D"}},
    )
    result = _parse_section("*D → d", config=config)
    (rule,) = _structured_rules(result.document)
    assert rule.raw == "*D → d"
    assert render_legacy_rule_fields(rule)["stages"] == ["D", "t"]
    assert result.unmatched_manual_mappings == []
    assert result.unmatched_corrections == []


def test_else_copies_only_the_immediately_preceding_environment() -> None:
    result = _parse_section("a → b / _#", "c → d / #_", "e → f / else")
    rules = list(_structured_rules(result.document))
    assert rules[2].env is None
    assert rules[2].exception == rules[1].env


def test_else_after_else_keeps_its_environment() -> None:
    """The first ``else`` has no ``env`` left for the second one to copy."""
    result = _parse_section("a → b / _#", "c → d / else", "e → f / else")
    rules = list(_structured_rules(result.document))
    assert rules[1].exception == rules[0].env
    assert rules[2].exception is None
    assert render_legacy_rule_fields(rules[2])["env"] == "else"


def test_else_copies_position_only_environment() -> None:
    result = _parse_section("a → b / medially", "c → d / else")
    rules = list(_structured_rules(result.document))
    assert rules[1].env is None
    assert rules[1].exception is not None
    assert rules[1].exception.position == rules[0].env.position


def test_else_after_other_environment_text_is_not_catch_all() -> None:
    result = _parse_section("a → b / #_", "c → d / _# else")
    rules = list(_structured_rules(result.document))
    assert rules[1].exception is None
    assert rules[1].env is not None or rules[1].comment

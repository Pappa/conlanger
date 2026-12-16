"""Walk Index Diachronica HTML into a structured index document (identity fields)."""

from __future__ import annotations

from pathlib import Path

from lxml import html

from conlanger.structured.config.models import ParserConfig
from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.parse.build import build_structured_rule_from_surface
from conlanger.structured.parse.models import (
    HtmlParseResult,
    StructuredManualMappingMatch,
    UnparsedRuleDiagnostic,
)
from conlanger.structured.parse.overlays import (
    apply_manual_mappings,
    apply_section_mappings,
    apply_series_expansions,
)
from conlanger.structured.parse.section_policy import (
    resolve_catch_all_else_rules,
    skipped_rule_status,
    skipped_section_status,
)
from conlanger.utils.file_io import (
    MANUAL_MAPPINGS_MATCHED_CSV_COLUMNS,
    MANUAL_MAPPINGS_MATCHED_CSV_NAME,
    write_csv_rows,
)
from conlanger.utils.gloss import is_quoted_prose_paragraph
from conlanger.utils.parsing import (
    extract_element_text,
    normalize_sub_tags,
    parse_section_heading,
    strip_whitespace,
)


def parse_html_tree(
    doc: html.HtmlElement,
    config: ParserConfig,
    *,
    source_file: str = "index",
) -> HtmlParseResult:
    """Parse a loaded Index Diachronica HTML tree into a ``StructuredIndex``."""
    result = HtmlParseResult(
        document=StructuredIndex(name="Index Diachronica"),
        config=config,
    )
    normalised = normalize_sub_tags(doc)
    current_section_index = ""
    current_section_name = ""
    current_section_mappings: dict[str, str] = {}

    def update_section(index: str, name: str) -> None:
        nonlocal current_section_index, current_section_name, current_section_mappings
        current_section_index = index
        current_section_name = name
        current_section_mappings = config.resolved_section_mappings(index)

    def parse_rule_string(
        rule_id: str | None,
        source: str,
        raw: str,
    ) -> StructuredRule:
        skip_status, skip_comment = skipped_rule_status(rule_id, config)
        if skip_status == "skipped":
            return StructuredRule(
                rule_id=rule_id or "",
                source=source,
                raw=raw,
                status=skip_status,
                comment=skip_comment,
            )

        working = raw
        if rule_id and rule_id in config.corrections:
            working = config.corrections[rule_id]
            result.matched_correction_ids.add(rule_id)

        working, hits = apply_manual_mappings(working, config.manual_mappings)
        for hit in hits:
            result.matched_manual_froms.add(hit.from_text)
            if rule_id:
                result.manual_mapping_matches.append(
                    StructuredManualMappingMatch(
                        section_index=current_section_index,
                        section_name=current_section_name,
                        rule_id=rule_id,
                        source=source,
                        from_text=hit.from_text,
                        to_text=hit.to_text,
                    )
                )

        if is_quoted_prose_paragraph(working):
            return StructuredRule(
                rule_id=rule_id or "",
                source=source,
                raw=raw,
                comment=raw.strip(),
            )

        working = apply_section_mappings(working, current_section_mappings)
        working = apply_series_expansions(working, config.series_expansions)
        built = build_structured_rule_from_surface(
            rule_id=rule_id or "",
            source=source,
            raw=raw,
            working_line=working,
            ipa_mappings=config.resolved_ipa_mappings(),
        )
        if not built.parsed and rule_id:
            result.unparsed_rules.append(
                UnparsedRuleDiagnostic(
                    rule_id=rule_id,
                    section_index=current_section_index,
                    reason=built.skip_reason or "unknown",
                )
            )
        elif built.env_fallback and rule_id:
            result.unparsed_rules.append(
                UnparsedRuleDiagnostic(
                    rule_id=rule_id,
                    section_index=current_section_index,
                    reason=f"env_fallback:{built.env_fallback}",
                )
            )
        if built.parsed:
            result.typed_stages_rule_count += 1
        return built.rule

    update_section("", "")

    for sec in normalised.xpath("//section[@id]"):
        h2s = sec.xpath("./h2")
        if not h2s:
            continue
        h2_text = strip_whitespace("".join(h2s[0].itertext()))
        section_index, name = parse_section_heading(h2_text)
        if not name or not section_index:
            continue

        update_section(section_index, name)

        rules: list[StructuredRule] = []
        citation: str | None = None
        comments: list[str] = []

        for p in sec.xpath("./p"):
            cls = p.get("class", "")
            if "schg" in cls:
                rule_id = p.get("id", "")
                line = getattr(p, "sourceline", None) or 0
                source = f"{source_file}:{line}"
                raw = extract_element_text(p)
                rules.append(parse_rule_string(rule_id or None, source, raw))
                continue

            comment = strip_whitespace(extract_element_text(p))
            if not comment:
                continue
            if citation is None:
                citation = comment
            else:
                comments.append(comment)

        section_rules = resolve_catch_all_else_rules(rules) if rules else None
        section = StructuredSection(section=name, index=section_index)
        if citation is not None:
            section.citation = citation
        if comments:
            section.comments = comments
        if section_rules:
            section.rules = section_rules
        section_status = skipped_section_status(section_index, config)
        if section_status is not None:
            section.status = section_status
        result.document.sections.append(section)

    return result


UNPARSED_RULES_CSV_NAME = "unparsed_rules.csv"
UNPARSED_RULES_CSV_COLUMNS = ("rule_id", "section_index", "reason")


def write_structured_parse_diagnostics(
    parse_result: HtmlParseResult,
    parse_dir: Path,
) -> None:
    """Write structured parse debug artifacts under ``diagnostics/structured/parse/``."""
    parse_dir.mkdir(parents=True, exist_ok=True)
    rows = [match.model_dump() for match in parse_result.manual_mapping_matches]
    write_csv_rows(
        parse_dir / MANUAL_MAPPINGS_MATCHED_CSV_NAME,
        rows,
        MANUAL_MAPPINGS_MATCHED_CSV_COLUMNS,
    )
    unparsed_rows = [row.model_dump() for row in parse_result.unparsed_rules]
    write_csv_rows(
        parse_dir / UNPARSED_RULES_CSV_NAME,
        unparsed_rows,
        UNPARSED_RULES_CSV_COLUMNS,
    )

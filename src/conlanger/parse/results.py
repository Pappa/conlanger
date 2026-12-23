"""Pydantic models for HTML parse."""

from __future__ import annotations

from pydantic import Field

from conlanger.parse.config.models import ParserConfig
from conlanger.parse.models.document import IndexDocument
from conlanger.parse.models.segments import StrictModel
from conlanger.utils.models import FrozenStrictModel


class ManualMappingHit(FrozenStrictModel):
    from_text: str
    to_text: str


class ManualMappingMatch(FrozenStrictModel):
    section_index: str
    section_name: str
    rule_id: str
    source: str
    from_text: str
    to_text: str


class UnparsedRuleDiagnostic(FrozenStrictModel):
    rule_id: str
    section_index: str
    reason: str


class HtmlParseResult(StrictModel):
    document: IndexDocument
    manual_mapping_matches: list[ManualMappingMatch] = Field(default_factory=list)
    matched_manual_froms: set[str] = Field(default_factory=set)
    matched_correction_ids: set[str] = Field(default_factory=set)
    unparsed_rules: list[UnparsedRuleDiagnostic] = Field(default_factory=list)
    typed_stages_rule_count: int = 0
    config: ParserConfig = Field(repr=False, exclude=True)

    @property
    def unmatched_manual_mappings(self) -> list[str]:
        return sorted(
            row.from_text
            for row in self.config.manual_mappings
            if row.from_text not in self.matched_manual_froms
        )

    @property
    def unmatched_corrections(self) -> list[str]:
        return sorted(
            rule_id
            for rule_id in self.config.corrections
            if rule_id not in self.matched_correction_ids
        )

"""Applier-neutral config models for shared ``config/`` YAML (structured stack)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from conlanger.utils.mappings import FeatureMapping
from conlanger.utils.series import section_index_prefixes


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SkipSection(_Strict):
    id: str
    reason: str = ""


class SkipRule(_Strict):
    id: str
    reason: str = ""


class ManualMapping(_Strict):
    """One owner-authored substring rewrite from ``manual_mappings``."""

    from_text: str
    to_text: str
    reason: str = ""
    use_regex: bool = False
    comment: bool = False
    count: int

    @model_validator(mode="before")
    @classmethod
    def set_default_count(cls, values: dict[str, Any]) -> dict[str, Any]:
        if values.get("count", None) is not None:
            return values
        if values.get("use_regex", False):
            values["count"] = 0
        else:
            values["count"] = -1
        return values


class IpaMapping(_Strict):
    index_feature: str
    ipa_target: str
    confidence: str | None = None
    notes: str = ""


class ParserConfig(_Strict):
    """Parse-time config: mapping tables plus runtime parser settings."""

    manual_mappings: list[ManualMapping] = Field(default_factory=list)
    ipa_mappings: tuple[IpaMapping, ...] = Field(default_factory=tuple)
    ipa_mappings_confidence: frozenset[str] = frozenset()
    feature_mappings: dict[str, FeatureMapping] = Field(default_factory=dict)
    corrections: dict[str, str] = Field(default_factory=dict)
    series_expansions: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    section_mappings_sections: dict[str, dict[str, str]] = Field(default_factory=dict)
    skip_sections: list[SkipSection] = Field(default_factory=list)
    skip_rules: list[SkipRule] = Field(default_factory=list)

    @field_validator("skip_sections", mode="before")
    @classmethod
    def set_skip_sections(cls, values: Any) -> list[SkipSection]:
        if isinstance(values, list):
            return [SkipSection(**value) for value in values]
        raise ValueError("skip_sections must be a list of SkipSection objects")

    @field_validator("skip_rules", mode="before")
    @classmethod
    def set_skip_rules(cls, values: Any) -> list[SkipRule]:
        if isinstance(values, list):
            return [SkipRule(**value) for value in values]
        raise ValueError("skip_rules must be a list of SkipRule objects")

    @field_validator("series_expansions", mode="before")
    @classmethod
    def set_series_expansions(cls, values: Any) -> dict[str, tuple[str, ...]]:
        if isinstance(values, dict) and all(
            isinstance(value, list) for value in values.values()
        ):
            return {str(key): tuple(value) for key, value in values.items()}
        raise ValueError("series_expansions must be a dict of series expansion objects")

    def resolved_ipa_mappings(self) -> dict[str, str]:
        """Return IPA char → target map, optionally filtered by confidence."""
        if not self.ipa_mappings_confidence:
            return {
                row.index_feature: row.ipa_target
                for row in self.ipa_mappings
                if row.ipa_target
            }
        return {
            row.index_feature: row.ipa_target
            for row in self.ipa_mappings
            if row.confidence in self.ipa_mappings_confidence and row.ipa_target
        }

    def resolved_section_mappings(self, section_index: str) -> dict[str, str]:
        """Merge section rows via longest-prefix ancestry; child overrides parent."""
        result: dict[str, str] = {}
        for prefix in section_index_prefixes(section_index):
            section_map = self.section_mappings_sections.get(prefix)
            if section_map:
                result.update(section_map)
        return result

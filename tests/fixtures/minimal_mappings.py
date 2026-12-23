"""Stable inline mapping fixtures for tests (ticket 102).

Owned by tests only — not read from production ``config/`` paths.
"""

from __future__ import annotations

from conlanger.compile.models.config import CompilerConfig
from conlanger.utils.mappings import FeatureMapping

MINIMAL_GROUP_MAPPINGS: dict[str, str] = {
    "A": "O:[+delrel]",
    "B": "V:[+back]",
    "D": "P:[+voice]",
    "E": "V:[+front]",
    "H": "[-place]",
    "J": "{L,G}",
    "K": "C:[-front,+back,+hi,-lo]",
    "Ḱ": "C:[+front,+hi,-lo]",
    "P": "C:[+labial]",
    "Q": "{C:[-front,+back,-hi,-lo],[+click]}",
    "R": "[+son,-syll]",
    "S": "P",
    "T": "P:[-voice]",
    "U": "%",
    "W": "G",
    "Z": "[+cont]",
}


def _feature_mapping_rows(
    rows: list[tuple[str, str, str, str]],
) -> dict[str, FeatureMapping]:
    return {
        index_feature: FeatureMapping(
            index_feature=index_feature,
            mapping_kind=mapping_kind,
            asca_target=asca_target,
            confidence=confidence,
        )
        for index_feature, mapping_kind, asca_target, confidence in rows
    }


def minimal_parser_feature_mappings() -> dict[str, FeatureMapping]:
    """Parse-tier mappings (Index synonyms / cleaned-index names)."""
    return _feature_mapping_rows(
        [
            ("voiced", "rename", "voice", "high"),
            ("sibilant", "rename", "strident", "high"),
            ("short", "rename_invert", "long", "high"),
            ("glottalized", "rename", "glottal", "high"),
            ("high tone", "tone", "5", "high"),
            ("low tone", "tone", "1", "high"),
            ("falling tone", "tone", "51", "high"),
            ("low falling tone", "tone", "21", "high"),
            ("high rising tone", "tone", "35", "high"),
        ]
    )


def minimal_compile_feature_mappings() -> dict[str, FeatureMapping]:
    """Compile-tier mappings (ASCA targets, bundles, polarity inverts)."""
    return _feature_mapping_rows(
        [
            ("glottal", "rename_polarity", "place", "high"),
            ("close-mid", "bundle", "-hi,-lo,+tense", "high"),
            ("open-mid", "bundle", "-hi,-lo,-tense", "high"),
            ("open", "rename", "lo", "high"),
            ("closed", "rename", "hi", "high"),
            ("dental", "bundle", "+cor,+anterior,+dist", "high"),
            ("alveolar", "bundle", "+cor,+anterior,-dist", "high"),
            ("palatal", "bundle", "+cor,+dist", "high"),
            ("velar", "bundle", "-fr,+bk,+hi,-lo", "high"),
            ("uvular", "bundle", "-fr,+bk,-hi,-lo", "high"),
        ]
    )


def minimal_feature_mappings() -> dict[str, FeatureMapping]:
    """Union of parse + compile tiers (legacy helper tests)."""
    merged = dict(minimal_parser_feature_mappings())
    merged.update(minimal_compile_feature_mappings())
    return merged


def minimal_compiler_config() -> CompilerConfig:
    return CompilerConfig(
        group_mappings=MINIMAL_GROUP_MAPPINGS,
        feature_mappings=minimal_compile_feature_mappings(),
        series_mappings_sections={
            "6": {"s₁": "F", "s₂": "F", "s₃": "F"},
        },
    )

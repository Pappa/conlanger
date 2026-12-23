"""Parse vs compile feature-mapping tiers (ticket 0060)."""

from __future__ import annotations

from conlanger.compile.tools.asca.pipeline import (
    compile_asca_field_pre_subscript,
    compile_asca_rule_fields,
)
from conlanger.utils.mappings import normalize_feature_matrices_in_field
from tests.fixtures.minimal_mappings import (
    minimal_compiler_config,
    minimal_parser_feature_mappings,
)


def test_parse_tier_does_not_apply_compile_bundles():
    text = normalize_feature_matrices_in_field(
        "C[+dental]", minimal_parser_feature_mappings()
    )
    assert text == "C[+dental]"


def test_compile_applies_bundle_mappings_not_loaded_at_parse():
    compiled = compile_asca_field_pre_subscript(
        "_C[+dental]",
        compiler_config=minimal_compiler_config(),
    )
    assert compiled == "_C[+cor,+anterior,+dist]"


def test_compile_mappings_apply_to_classified_position_in_env():
    """``position.in`` projection must not discard compile-tier matrix renames."""
    env = "<(..)_(..)>:[+closed]"
    rule = compile_asca_rule_fields(
        "aj aw",
        "e:[+long] o:[+long]",
        env=env,
        compiler_config=minimal_compiler_config(),
    )
    assert "<(..)_(..)>:[+hi]" in rule


def test_two_tier_glottalized_matches_legacy_polarity():
    text = normalize_feature_matrices_in_field(
        "k[- glottalized]", minimal_parser_feature_mappings()
    )
    assert text == "k[-glottal]"
    compiled = compile_asca_field_pre_subscript(
        text,
        compiler_config=minimal_compiler_config(),
    )
    assert compiled == "k[+place]"

"""Parse vs compile feature-mapping tiers (ticket 0060)."""

from __future__ import annotations

from conlanger.compile.tools.asca.pipeline import (
    compile_asca_field_pre_subscript,
    compile_asca_rule_fields,
)
from conlanger.ingest.models.index_models import IndexRule
from conlanger.ingest.utils.corpus_apply import apply_feature_mappings
from tests.fixtures.minimal_mappings import (
    minimal_compile_feature_mappings,
    minimal_compiler_config,
    minimal_parser_feature_mappings,
)


def test_parse_tier_does_not_apply_compile_bundles():
    rule = IndexRule(raw="x", source="t", stages=["C[+dental]"])
    apply_feature_mappings(rule, minimal_parser_feature_mappings())
    assert rule.stages == ["C[+dental]"]


def test_compile_tier_does_not_run_at_parse():
    rule = IndexRule(raw="x", source="t", stages=["C[+voiced]"])
    apply_feature_mappings(rule, minimal_compile_feature_mappings())
    assert rule.stages == ["C[+voiced]"]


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
    rule = IndexRule(raw="x", source="t", stages=["k[- glottalized]"])
    apply_feature_mappings(rule, minimal_parser_feature_mappings())
    assert rule.stages == ["k[-glottal]"]
    compiled = compile_asca_field_pre_subscript(
        rule.stages[0],
        compiler_config=minimal_compiler_config(),
    )
    assert compiled == "k[+place]"

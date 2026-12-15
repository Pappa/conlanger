from conlanger.structured.config.models import ManualMapping
from conlanger.structured.parse.overlays import (
    apply_manual_mappings,
    apply_section_mappings,
    apply_series_expansions,
)


def test_apply_manual_mappings_replaces_in_order():
    mappings = [
        ManualMapping(from_text="a", to_text="b", count=-1),
        ManualMapping(from_text="b", to_text="c", count=-1),
    ]
    text, hits = apply_manual_mappings("xa", mappings)
    assert text == "xc"
    assert len(hits) == 2


def test_apply_section_mappings_longest_token_first():
    mapping = {"ab": "X", "a": "Y"}
    assert apply_section_mappings("zab", mapping) == "zX"


def test_apply_series_expansions_outside_braces():
    expansions = {"sₓ": ("s", "ʃ")}
    assert apply_series_expansions("sₓ → t", expansions) == "{s,ʃ} → t"

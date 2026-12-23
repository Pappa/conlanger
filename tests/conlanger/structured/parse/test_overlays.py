import pytest

from conlanger.structured.config.models import ManualMapping, ParserConfig
from conlanger.structured.parse.models import StructuredManualMappingHit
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


@pytest.mark.parametrize(
    ("text", "section_index", "sections", "expected"),
    [
        pytest.param(
            "*DZ → z",
            "1.0",
            {"1.0": {"*D": "D", "*DZ": "dz"}},
            "dz → z",
            id="longest-from-first",
        ),
        pytest.param(
            "plain", "", {"1.0": {"*D": "D"}}, "plain", id="empty-section-index"
        ),
        pytest.param("plain", "9.9", {}, "plain", id="no-section-row"),
        pytest.param(
            "no token", "1.0", {"1.0": {"*D": "D"}}, "no token", id="token-absent"
        ),
        pytest.param("", "1.0", {"1.0": {"*D": "D"}}, "", id="empty-text"),
        pytest.param(
            "token",
            "1.0",
            {"1.0": {"": "X", "token": "T"}},
            "T",
            id="skips-empty-from-key",
        ),
    ],
)
def test_apply_section_mappings(text, section_index, sections, expected):
    config = ParserConfig(
        ipa_mappings_confidence=frozenset({"high"}),
        section_mappings_sections=sections,
    )
    mappings = config.resolved_section_mappings(section_index)
    assert apply_section_mappings(text, mappings) == expected


@pytest.mark.parametrize(
    (
        "input",
        "from_text",
        "to_text",
        "reason",
        "use_regex",
        "expected_text",
        "expected_hit_from",
        "expected_hit_to",
    ),
    [
        pytest.param(
            "a → b / _C",
            "zzz",
            "Q",
            "",
            False,
            "a → b / _C",
            None,
            None,
            id="miss-unchanged",
        ),
        pytest.param(
            "a → b",
            "a → b",
            "x → y",
            "",
            False,
            "x → y",
            "a → b",
            "x → y",
            id="literal-hit",
        ),
        pytest.param(
            "",
            "a",
            "b",
            "",
            False,
            "",
            None,
            None,
            id="empty-text",
        ),
        pytest.param(
            "x",
            None,
            "",
            "",
            False,
            "x",
            None,
            None,
            id="empty-mapping-list",
        ),
        pytest.param(
            "foo123",
            "123",
            "N",
            "",
            True,
            "fooN",
            "123",
            "N",
            id="regex-hit",
        ),
        pytest.param(
            "rewrite (\\d+) → (\\d+) on 1 → 2",
            r"(\d+) → (\d+)",
            r"\2 → \1",
            "",
            True,
            "rewrite (\\d+) → (\\d+) on 2 → 1",
            r"(\d+) → (\d+)",
            r"\2 → \1",
            id="regex-group-backreference",
        ),
        pytest.param(
            "keep",
            "",
            "X",
            "",
            False,
            "keep",
            None,
            None,
            id="skips-empty-from-text",
        ),
    ],
)
def test_apply_manual_mappings(
    input,
    from_text,
    to_text,
    reason,
    use_regex,
    expected_text,
    expected_hit_from,
    expected_hit_to,
):
    if from_text is None:
        mappings: list[ManualMapping] = []
    else:
        mappings = [
            ManualMapping(
                from_text=from_text,
                to_text=to_text,
                reason=reason,
                use_regex=use_regex,
            )
        ]
    working, hits = apply_manual_mappings(input, mappings)
    assert working == expected_text
    if expected_hit_from is None:
        assert hits == []
    else:
        assert hits == [
            StructuredManualMappingHit(
                from_text=expected_hit_from, to_text=expected_hit_to
            )
        ]


@pytest.mark.parametrize(
    ("rule", "expected"),
    [
        ("sₓ → ʃ", "{s₁,s₂,s₃} → ʃ"),
        ("{Hₓ,m̩,n̩} → a", "{h₁,h₂,h₃,m̩,n̩} → a"),
        ("sₓ → ʃ / _sₓ", "{s₁,s₂,s₃} → ʃ / _{s₁,s₂,s₃}"),
        ("sₓ → ʃ / _sₓ ! Hₓ_", "{s₁,s₂,s₃} → ʃ / _{s₁,s₂,s₃} ! {h₁,h₂,h₃}_"),
    ],
)
def test_apply_series_expansions(rule, expected):
    expansions = {
        "sₓ": ("s₁", "s₂", "s₃"),
        "Hₓ": ("h₁", "h₂", "h₃"),
    }
    assert apply_series_expansions(rule, expansions) == expected

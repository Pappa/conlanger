"""Tier-3 prose goldens. Expected fields are the legacy parse of each line."""

from __future__ import annotations

import pytest
from lxml import html

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.config.models import ParserConfig
from conlanger.structured.io import dump_structured_rule, load_structured_rule
from conlanger.structured.parse.build import (
    StructuredRuleBuildResult,
    build_structured_rule_from_surface,
)
from conlanger.structured.parse.html_source import parse_html_tree
from conlanger.structured.parse.overlays import apply_manual_mappings
from conlanger.structured.parse.section_policy import resolve_catch_all_else_rules
from conlanger.structured.render.legacy_strings import render_legacy_rule_fields


def _build(raw: str) -> StructuredRuleBuildResult:
    return build_structured_rule_from_surface(
        rule_id="golden",
        source="golden",
        raw=raw,
        working_line=raw,
        ipa_mappings={},
    )


def _fields(raw: str) -> dict:
    result = _build(raw)
    assert result.parsed, result.skip_reason
    rendered = render_legacy_rule_fields(result.rule)
    rendered["comment"] = result.rule.comment
    rendered["sporadic"] = result.rule.sporadic
    return rendered


def test_blin_t_medial_position() -> None:
    fields = _fields("t → r / medially")
    assert fields["stages"] == ["t", "r"]
    assert fields["env"] == {"position": {"medial": True}}
    assert fields["exception"] is None
    assert fields["comment"] is None
    assert fields["sporadic"] is None


def test_egyptian_arabic_v_keeps_in_environment_string() -> None:
    fields = _fields("V → Vː / C_CV in U[-stress]")
    assert fields["stages"] == ["V", "Vː"]
    assert fields["env"] == "C_CV in U[-stress]"
    assert fields["exception"] is None


@pytest.mark.parametrize(
    ("raw", "env"),
    [
        ("t → k / near C", {"position": {"near": "C"}}),
        ("t → k / adjacent to {p,m}", {"position": {"adjacent_to": "{p,m}"}}),
        ("t → k / in U[+closed]", {"position": {"in": "U[+closed]"}}),
        ("a(ː) → ɑ(ː) / near [+emphatic]", {"position": {"near": "[+emphatic]"}}),
        ("a → e / C_V in U#", {"context": "C_V", "position": {"in": "U#"}}),
    ],
)
def test_neighbour_position_renders_legacy_mapping(raw: str, env: dict) -> None:
    fields = _fields(raw)
    assert fields["env"] == env
    assert fields["exception"] is None


def test_penult_exception_renders_position_mapping() -> None:
    fields = _fields("k → ∅ / V_C ! penult")
    assert fields["stages"] == ["k", "∅"]
    assert fields["env"] == "V_C"
    assert fields["exception"] == {"position": {"penult": True}}
    assert fields["comment"] == "penult"


def test_sporadic_gloss_sets_flag_and_strips_environment() -> None:
    fields = _fields("qu → w / _{f,s} (sporadic)")
    assert fields["stages"] == ["qu", "w"]
    assert fields["env"] == "_{f,s}"
    assert fields["comment"] == "(sporadic)"
    assert fields["sporadic"] is True


def test_dialectal_environment_and_semicolon_comment() -> None:
    fields = _fields("ɡʲ → j / dialectal ; in southern dialects")
    assert fields["stages"] == ["ɡʲ", "j"]
    assert fields["env"] == {"dialect": True}
    assert fields["comment"] == "in southern dialects"
    assert fields["sporadic"] is None


def test_in_dialects_phrase_becomes_dialect_name() -> None:
    fields = _fields("ɡʲ → j / in southern dialects")
    assert fields["env"] == {"dialect": "southern"}
    assert fields["comment"] is None


def test_stress_prose_attaches_input_matrix_and_comment() -> None:
    fields = _fields("a → e / _# when unstressed")
    assert fields["stages"] == ["a:[-stress]", "e"]
    assert fields["env"] == "_#"
    assert fields["comment"] == "when unstressed"


def test_unstressed_penult_becomes_syllable_environment() -> None:
    fields = _fields("V → ∅ / in the unstressed penult")
    assert fields["env"] == "%_"
    assert fields["comment"] == "in the unstressed penult"


def test_bare_position_and_editorial_in() -> None:
    final = _fields("t → k / final syllable")
    assert final["env"] == "U#"
    assert final["comment"] == "final syllable"
    editorial = _fields("t → k / in #U")
    assert editorial["env"] == "#U"
    assert editorial["comment"] is None


def test_trailing_stage_gloss_moves_to_comment() -> None:
    fields = _fields("k q → tʃ {ɡ,q} (ɡ is more common)")
    assert fields["stages"] == ["k q", "tʃ {ɡ,q}"]
    assert fields["env"] is None
    assert fields["comment"] == "(ɡ is more common)"


def test_unresolved_prose_environment_round_trips() -> None:
    fields = _fields("t → k / if _#")
    assert fields["stages"] == ["t", "k"]
    assert fields["env"] == "if _#"
    assert fields["comment"] is None


def test_unparsed_remainder_keeps_position_and_dialect() -> None:
    medial = _build("t → k / _[ when medially")
    assert medial.parsed, medial.skip_reason
    assert medial.env_fallback == "env:_["
    assert render_legacy_rule_fields(medial.rule)["env"] == {
        "position": {"medial": True}
    }
    assert medial.rule.comment == "_["

    dialect = _build("t → k / _[ in southern dialects")
    assert dialect.parsed, dialect.skip_reason
    assert dialect.env_fallback == "env:_["
    assert render_legacy_rule_fields(dialect.rule)["env"] == {"dialect": "southern"}
    assert dialect.rule.comment == "_["


def test_blin_else_after_word_boundary_mapping() -> None:
    config = load_parser_config()
    mapped, _hits = apply_manual_mappings(
        "{x,ɢ}(ʷ) → ∅ / at word boundaries",
        config.manual_mappings,
    )
    previous = build_structured_rule_from_surface(
        rule_id="Blin-ɢ",
        source="golden",
        raw="{x,ɢ}(ʷ) → ∅ / at word boundaries",
        working_line=mapped,
        ipa_mappings={},
    )
    catch_all = _build("ɢ(ʷ) → x(ʷ) / else")
    assert previous.parsed and catch_all.parsed
    resolved = resolve_catch_all_else_rules([previous.rule, catch_all.rule])
    rendered = render_legacy_rule_fields(resolved[1])
    assert rendered["env"] is None
    assert rendered["exception"] == "#_, _#"
    assert render_legacy_rule_fields(resolved[0])["env"] == "#_, _#"


def test_unparsed_environment_clears_to_comment() -> None:
    result = _build("t → k / _[")
    assert result.parsed, result.skip_reason
    assert result.env_fallback == "env:_["
    assert result.rule.env is None
    assert result.rule.comment == "_["
    rendered = render_legacy_rule_fields(result.rule)
    assert rendered["stages"] == ["t", "k"]
    assert rendered["env"] is None


def test_else_rule_copies_previous_environment_as_exception() -> None:
    previous = _build("{x,ɢ}(ʷ) → ∅ / #_, _#")
    catch_all = _build("ɢ(ʷ) → x(ʷ) / else (sporadic)")
    assert previous.parsed and catch_all.parsed
    resolved = resolve_catch_all_else_rules([previous.rule, catch_all.rule])
    rendered = render_legacy_rule_fields(resolved[1])
    assert rendered["stages"] == ["ɢ(ʷ)", "x(ʷ)"]
    assert rendered["env"] is None
    assert rendered["exception"] == "#_, _#"
    assert resolved[1].sporadic is True
    assert resolved[1].comment == "(sporadic)"
    assert render_legacy_rule_fields(resolved[0])["env"] == "#_, _#"


def test_else_without_previous_environment_stays_else() -> None:
    only = _build("t → k / else")
    resolved = resolve_catch_all_else_rules([only.rule])
    assert render_legacy_rule_fields(resolved[0])["env"] == "else"


def test_env_fallback_is_listed_in_parse_diagnostics() -> None:
    fragment = """
    <html><body>
      <section id="main">
        <h2>1.1 Sample</h2>
        <p>Citation</p>
        <p class="schg" id="bad-env">t → k / _[</p>
      </section>
    </body></html>
    """
    result = parse_html_tree(html.fromstring(fragment), ParserConfig())
    reasons = [row.reason for row in result.unparsed_rules]
    assert reasons == ["env_fallback:env:_["]
    rules = result.document.sections[0].rules or []
    assert rules[0].stages
    assert rules[0].env is None
    assert rules[0].comment == "_["
    assert result.typed_stages_rule_count == 1


def test_position_mapping_round_trips_through_structured_yaml() -> None:
    result = _build("t → r / medially")
    assert result.parsed
    restored = load_structured_rule(dump_structured_rule(result.rule))
    assert render_legacy_rule_fields(restored)["env"] == {"position": {"medial": True}}
    near = _build("t → k / near C")
    restored_near = load_structured_rule(dump_structured_rule(near.rule))
    assert render_legacy_rule_fields(restored_near)["env"] == {
        "position": {"near": "C"}
    }


def test_double_slash_splits_environment_and_penult_tail() -> None:
    fields = _fields("t → k / a // penult")
    assert fields["env"] == "a"
    assert fields["exception"] == {"position": {"penult": True}}
    assert fields["comment"] == "penult"


def test_double_slash_tail_is_comment_when_exception_exists() -> None:
    fields = _fields("t → k / a // leftover ! b_")
    assert fields["env"] == "a"
    assert fields["exception"] == "b_"
    assert fields["comment"] == "leftover"


def test_unparsed_exception_clears_to_comment() -> None:
    result = _build("t → k / _# ! _[")
    assert result.parsed, result.skip_reason
    assert result.env_fallback == "exception:_["
    assert result.rule.exception is None
    assert result.rule.comment == "_["
    rendered = render_legacy_rule_fields(result.rule)
    assert rendered["env"] == "_#"


def test_dialect_keeps_phonological_context() -> None:
    fields = _fields("t → k / _# in southern dialects")
    assert fields["env"] == {"context": "_#", "dialect": "southern"}


def test_exception_only_gloss_round_trips() -> None:
    fields = _fields("t → k / !V_ (sporadic)")
    assert fields["env"] is None
    assert fields["exception"] == "V_"
    assert fields["sporadic"] is True
    assert fields["comment"] == "(sporadic)"


def test_quoted_environment_gloss_moves_to_comment() -> None:
    fields = _fields("t → k / “nearby”")
    assert fields["env"] is None
    assert fields["comment"] == "“nearby”"


def test_conditional_matrix_merges_onto_input() -> None:
    fields = _fields("a → e / [+stress], usually when _#")
    assert fields["stages"] == ["a:[+stress]", "e"]
    assert fields["env"] == "_#"


def test_not_universal_sets_sporadic_focus() -> None:
    fields = _fields("t → k / not universal")
    assert fields["env"] == "_"
    assert fields["sporadic"] is True
    assert fields["comment"] == "not universal"


@pytest.mark.parametrize(
    ("raw", "env", "exception", "comment", "sporadic"),
    [
        # Menominee-æ
        (
            "æ → e / in odd syllables ! _{w,j}",
            "_",
            "_{w,j}",
            "in odd syllables",
            None,
        ),
        # Proto-Japonic-tʃ
        ("tʃ → s / maybe ! _#?", "_", "_#", "?; maybe", True),
        # Kiowa-Apache-d,j
        ("{d,j} → j / ∅ / _#", None, "_#", None, None),
        # Sardinian-r_2
        ("r → urː / #_e / Logudorese", "#_e", None, "Logudorese", None),
    ],
)
def test_prose_env_heads_and_tails_match_legacy(
    raw: str,
    env: str | None,
    exception: str | None,
    comment: str | None,
    sporadic: bool | None,
) -> None:
    fields = _fields(raw)
    assert fields["env"] == env
    assert fields["exception"] == exception
    assert fields["comment"] == comment
    assert fields["sporadic"] is sporadic


def test_short_only_exception_tail_moves_to_comment() -> None:
    """Palewyami-i: ``(! _H, short only)`` keeps ``_H`` as the exception."""
    fields = _fields("i → e / _CVC#, when stressed (! _H, short only)")
    assert fields["env"] == "_CVC#"
    assert fields["exception"] == "_H"
    assert fields["comment"] is not None
    assert "short only" in fields["comment"]


def test_semicolon_inside_parenthetical_keeps_env() -> None:
    """``;`` splits the parenthetical; the dangling ``(Souletin`` must not clear env."""
    fields = _fields("o → u / _n{C,#} (Souletin; some raising occurred elsewhere)")
    assert fields["env"] == "_n{C,#}"
    assert "Souletin" in fields["comment"]
    assert "some raising occurred elsewhere" in fields["comment"]


def test_bare_wildcard_matrix_env_is_kept() -> None:
    fields = _fields("— s → ∅ / []{l,r}_O")
    assert fields["env"] == "[]{l,r}_O"
    assert _fields("oː → ua / _[]")["env"] == "_[]"


def test_empty_matrix_stage_is_still_rejected() -> None:
    result = _build("a → []")
    assert not result.parsed


def test_bare_exception_matrix_is_not_merged_into_input() -> None:
    fields = _fields("ə̃(ː) → ɨ̃(ː) / ! [-long, +stress]")
    assert "[" not in fields["stages"][0]
    assert fields["exception"] == "[-long, +stress]"


def test_stress_after_optional_group_renders_feature() -> None:
    fields = _fields("a → ə / #(C,0)_($,0)” in U")
    assert ":[+stress]" in (fields["env"] or "")
    assert "”" not in (fields["env"] or "")


def test_stressed_literal_with_length_mark_stresses_first_segment() -> None:
    fields = _fields("”elːa → ea / _#")
    assert fields["stages"][0] == "e:[+stress]lːa"

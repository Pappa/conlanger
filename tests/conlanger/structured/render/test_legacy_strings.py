"""Tests for ``conlanger.structured.render.legacy_strings``."""

from __future__ import annotations

import pytest

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.config.models import FeatureMapping
from conlanger.structured.models.contexts import Context
from conlanger.structured.models.document import StructuredIndex, StructuredSection
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import (
    ClassSegment,
    Feature,
    LiteralSegment,
    MatrixSegment,
    Modifier,
    Stage,
    Subscript,
    SyllableSegment,
)
from conlanger.structured.parse.build import build_structured_rule_from_surface
from conlanger.structured.parse.grammar import parse_rule_surface
from conlanger.structured.parse.overlays import apply_series_expansions
from conlanger.structured.render.legacy_strings import (
    Tier1RenderError,
    render_legacy_index_rule,
    render_legacy_rule_fields,
    render_segment,
    structured_index_to_legacy_document,
)

_FEATURE_MAPPINGS = load_parser_config().feature_mappings

# Legacy YAML field shape for the same surface string (corrections not applied).
_LEGACY_FIELDS: dict[str, tuple[list[str], str | None, str | None]] = {
    "Proto-Omotic-VNC": (["VNC", "VːC[+voice]"], None, None),
    "Proto-Omotic-dz-ʃ-tʃ": (["dz ʃ tʃ", "ʒ s₁ s₂"], None, None),
    "Hiw-stress-v": (["V:[+stress]", "ə"], "_CV", None),
    "Saigon-Vietnamese-β,w": (["{β,w}", "bj~vj~v"], None, None),
    "Egyptian-Arabic-s,zˤ,ʒʃ": (["{s(ˤ),z(ˤ),ʒ}ʃ", "ʃː"], None, None),
    "Proto-Kypchak-b…n": (["b…n", "m…n"], None, None),
    "Kuskokwim-gap": (["C", "Cː"], "_V(…V)", None),
    "Kennebec-River-Abenaki-w_2": (["w", "∅"], "C_", "C = K"),
    "Egypto-Berber-CVʕ": (["CVʕ", "ħʔ"], None, "C = ɡw"),
    "Chamorro-V0V0": (["V₀V₀", "V₀"], None, None),
    "Proto-Chamic-C1C2": (["C₁C₂", "C₂"], None, None),
    "Comanche-s": (["s", "∅"], "Vₙ_", None),
}


def test_render_skipped_rule_has_empty_stages() -> None:
    rule = StructuredRule(
        rule_id="held-out",
        source="x",
        raw="prose",
        status="skipped",
        comment="note",
    )
    fields = render_legacy_rule_fields(rule)
    assert fields == {"stages": [], "env": None, "exception": None}


def test_render_literal_with_required_modifier() -> None:
    rule = StructuredRule(
        rule_id="sub",
        source="x",
        raw="s₁",
        stages=[
            Stage(slots=[[LiteralSegment(value="s", modifiers=[Modifier(value="₁")])]])
        ],
    )
    assert render_legacy_rule_fields(rule)["stages"] == ["s₁"]


def test_render_env_with_position_returns_mapping() -> None:
    rule = StructuredRule(
        rule_id="pos",
        source="x",
        raw="a → b / _",
        stages=[
            Stage(slots=[[LiteralSegment(value="a")]]),
            Stage(slots=[[LiteralSegment(value="b")]]),
        ],
        env=Context(patterns=[[LiteralSegment(value="_")]], position={"in": True}),
    )
    env = render_legacy_rule_fields(rule)["env"]
    assert isinstance(env, dict)
    assert env["context"] == "_"
    assert env["position"] == {"in": True}


def test_matrix_segment_renders_index_feature_names() -> None:
    rule = StructuredRule(
        rule_id="mx",
        source="x",
        raw="[+voiced] → b",
        stages=[
            Stage(
                slots=[
                    [
                        MatrixSegment(
                            features=[Feature(name="voiced", value="+")],
                            matrix_text="+voiced",
                        )
                    ]
                ]
            )
        ],
    )
    assert render_legacy_rule_fields(rule)["stages"] == ["[+voiced]"]


def test_structured_index_to_legacy_document_round_trip_shape() -> None:
    document = StructuredIndex(
        name="Index Diachronica",
        sections=[
            StructuredSection(
                section="S",
                index="1",
                rules=[
                    StructuredRule(
                        rule_id="r0",
                        source="html:1",
                        raw="a → b",
                        stages=[
                            Stage(slots=[[LiteralSegment(value="a")]]),
                            Stage(slots=[[LiteralSegment(value="b")]]),
                        ],
                    )
                ],
            )
        ],
    )
    legacy = structured_index_to_legacy_document(document)
    rule = legacy["sections"][0]["rules"][0]
    assert rule["stages"] == ["a", "b"]
    rendered = render_legacy_index_rule(document.sections[0].rules[0])  # type: ignore[index]
    assert rendered["stages"] == ["a", "b"]


def _render_surface(rule_id: str, raw_by_rule_id: dict[str, str]) -> dict:
    raw = raw_by_rule_id[rule_id]
    built = build_structured_rule_from_surface(
        rule_id=rule_id,
        source="golden",
        raw=raw,
        working_line=raw,
        ipa_mappings={},
    )
    assert built.parsed, built.skip_reason
    return render_legacy_rule_fields(built.rule, feature_mappings=_FEATURE_MAPPINGS)


@pytest.mark.parametrize("rule_id", sorted(_LEGACY_FIELDS))
def test_rendered_fields_match_legacy_parse(
    rule_id: str, surface_parse_golden_raw_by_rule_id: dict[str, str]
) -> None:
    stages, env, exception = _LEGACY_FIELDS[rule_id]
    rendered = _render_surface(rule_id, surface_parse_golden_raw_by_rule_id)
    assert rendered["stages"] == stages
    assert rendered["env"] == env
    assert rendered["exception"] == exception


def test_series_expansion_renders_as_a_set(
    surface_parse_golden_raw_by_rule_id: dict[str, str],
) -> None:
    raw = surface_parse_golden_raw_by_rule_id["Bench-sx"]
    expanded = apply_series_expansions(raw, {"sₓ": ("s₁", "s₂", "s₃")})
    built = build_structured_rule_from_surface(
        rule_id="Bench-sx",
        source="golden",
        raw=raw,
        working_line=expanded,
        ipa_mappings={},
    )
    assert built.parsed, built.skip_reason
    rendered = render_legacy_rule_fields(built.rule)
    assert rendered["stages"] == ["{s₁,s₂,s₃}", "ʃ"]


def test_feature_mappings_rewrite_matrix_names() -> None:
    mappings = {
        "voiced": FeatureMapping(
            index_feature="voiced", mapping_kind="rename", asca_target="voice"
        ),
        "short": FeatureMapping(
            index_feature="short", mapping_kind="rename_invert", asca_target="long"
        ),
        "low tone": FeatureMapping(
            index_feature="low tone", mapping_kind="tone", asca_target="11"
        ),
        "alveolar": FeatureMapping(
            index_feature="alveolar", mapping_kind="bundle", asca_target="+cor"
        ),
        "other": FeatureMapping(
            index_feature="other", mapping_kind="custom", asca_target="unused"
        ),
    }
    parsed = parse_rule_surface(
        "a → C[+voiced,+short,+low tone,-low tone,+alveolar,+other]"
    )
    rule = StructuredRule(
        rule_id="proj",
        source="s",
        raw="a",
        stages=parsed.stages,
    )
    rendered = render_legacy_rule_fields(rule, feature_mappings=mappings)
    assert rendered["stages"][1] == "C[+voice,-long,tone:11,-low tone,+cor,+other]"


def test_optional_modifier_stays_on_the_set() -> None:
    parsed = parse_rule_surface("{x,ɢ}(ʷ) → ∅")
    rendered = render_legacy_rule_fields(
        StructuredRule(
            rule_id="set-mod",
            source="s",
            raw="{x,ɢ}(ʷ) → ∅",
            stages=parsed.stages,
        )
    )
    assert rendered["stages"] == ["{x,ɢ}(ʷ)", "∅"]


def test_environment_keeps_spaces_outside_brackets() -> None:
    parsed = parse_rule_surface("kʼ → k / #_, _#")
    rendered = render_legacy_rule_fields(
        StructuredRule(
            rule_id="space",
            source="s",
            raw="kʼ → k / #_, _#",
            stages=parsed.stages,
            env=parsed.env,
        )
    )
    assert rendered["env"] == "#_, _#"


@pytest.mark.parametrize(
    ("surface", "stages", "env"),
    [
        ("V”_ → a", ["V:[+stress]_", "a"], None),
        ("”a:[+long] → b", ["a:[+stress,+long]", "b"], None),
        ("”V:[+long] → b", ["V:[+stress]:[+long]", "b"], None),
        ("”V[+voice] → b", ["V:[+stress][+voice]", "b"], None),
        ("a:[+long] → b", ["a:[+long]", "b"], None),
        ("*”V → a", ["V:[+stress]", "a"], None),
        ("*”{a,e} → b", ["*{a:[+stress],e:[+stress]}", "b"], None),
        ("a”b → c", ["ab:[+stress]", "c"], None),
        ("a” → b", ["a”", "b"], None),
        ("a → b / V”_", ["a", "b"], "V:[+stress]_"),
        ("”{a,b} → ə", ["{a:[+stress],b:[+stress]}", "ə"], None),
    ],
)
def test_stress_shapes_match_legacy_normalization(
    surface: str, stages: list[str], env: str | None
) -> None:
    parsed = parse_rule_surface(surface)
    rendered = render_legacy_rule_fields(
        StructuredRule(
            rule_id="stress",
            source="s",
            raw=surface,
            stages=parsed.stages,
            env=parsed.env,
        )
    )
    assert rendered["stages"] == stages
    assert rendered["env"] == env


def test_render_segment_synthesizes_matrices_and_rejects_unknown_kinds() -> None:
    matrix = MatrixSegment(
        features=[
            Feature(name="long", value="+ "),
            Feature(name="tone", value="55"),
            Feature(name="voice", value="x"),
            Feature(name="bare", value=""),
        ]
    )
    assert render_segment(matrix) == "[+ long,tone:55,xvoice,bare]"
    syllable = SyllableSegment(features=[Feature(name="stress", value="+")])
    assert render_segment(syllable) == "U[+stress]"
    collective = LiteralSegment(
        value="s",
        subscript=Subscript(kind="collective", index="x"),
        modifiers=[Modifier(value="ʰ", optional=False)],
    )
    assert render_segment(collective) == "sʰₓ"
    assert (
        render_segment(
            LiteralSegment(value="s", subscript=Subscript(kind="series", index=None))
        )
        == "s"
    )
    positioned = StructuredRule(
        rule_id="pos",
        source="test",
        raw="a → b",
        env=Context(position={"initial": True}, dialect="north"),
    )
    assert render_legacy_rule_fields(positioned)["env"] == {
        "position": {"initial": True},
        "dialect": "north",
    }
    with pytest.raises(Tier1RenderError):
        render_segment(object())  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("segment", "expected"),
    [
        (
            ClassSegment(
                value="V",
                subscript=Subscript(kind="slot", index=2),
                stressed=True,
            ),
            "V:[+stress]₂",
        ),
        (
            ClassSegment(
                value="V",
                subscript=Subscript(kind="slot", index=1),
                stressed=True,
                features=[Feature(name="long", value="-")],
            ),
            "V:[+stress]₁[-long]",
        ),
        (
            ClassSegment(
                value="V",
                subscript=Subscript(kind="slot", index=1),
                features=[Feature(name="high", value="+")],
            ),
            "V₁[+high]",
        ),
    ],
)
def test_render_segment_places_stress_before_subscript(
    segment: ClassSegment, expected: str
) -> None:
    """Legacy shape: stress mark, then subscript, then any feature matrix."""
    assert render_segment(segment) == expected

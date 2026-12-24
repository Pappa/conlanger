import pytest

from conlanger.compile.tools.asca.group_mappings import (
    apply_asca_group_mappings_to_string,
    expand_grouping_letter,
)


@pytest.mark.parametrize(
    ("input", "expected"),
    [
        ("VR", "V[+son,-syll]"),
        ("#_VR", "#_V[+son,-syll]"),
        ("{V,R}", "{V,[+son,-syll]}"),
        ("V_R", "V_[+son,-syll]"),
        ("{Z,C[-voice],r}", "{[+cont],C[-voice],r}"),
        ("#_V{Z,C[-voice],r}", "#_V{[+cont],C[-voice],r}"),
        ("VCH", "VC[-place]"),
        ("E_", "V:[+front]_"),
        ("{j,E}", "{j,V:[+front]}"),
        ("{R,h}", "{[+son,-syll],h}"),
        ("O_ in #U (not universal)", "O_ in #% (not universal)"),
        ("U[+long]", "%[+long]"),
        ("_V[+high +ATR]", "_V[+high +ATR]"),
        ("V[+high +ATR]", "V[+high +ATR]"),
        ("a", "a"),
        ("", ""),
        (
            "Kʷ > K",
            "C:[-front,+back,+hi,-lo,+round] > C:[-front,+back,+hi,-lo]",
        ),
        (
            "Kʷ > K / _V[+round]",
            "C:[-front,+back,+hi,-lo,+round] > C:[-front,+back,+hi,-lo] / _V[+round]",
        ),
        ("Kʷy > ɕ", "C:[-front,+back,+hi,-lo,+round]y > ɕ"),
        (
            "i > ə / {P,K(ʷ),s}_",
            "i > ə / {C:[+labial],C:[-front,+back,+hi,-lo,+round],C:[-front,+back,+hi,-lo],s}_",
        ),
        ("Cʷ > C", "C:[+round] > C"),
        ("Kr > k", "C:[-front,+back,+hi,-lo]r > k"),
        ("rK > k", "rC:[-front,+back,+hi,-lo] > k"),
        ("Kw > k", "C:[-front,+back,+hi,-lo]w > k"),
        ("Sʷ", "C:[+labial]"),
        ("X > y", "X > y"),
        ("S > P", "P > C:[+labial]"),
        ("K(ʷ) > k", "{C:[-front,+back,+hi,-lo,+round],C:[-front,+back,+hi,-lo]} > k"),
        ("Qʷ > k", "{C:[-front,+back,-hi,-lo,+round],[+click,+round]} > k"),
        ("e > a / _R", "e > a / _[+son,-syll]"),
        ("e > a / _Ra", "e > a / _[+son,-syll]a"),
        ("SR", "P[+son,-syll]"),
        ("VOR > VːR", "VO[+son,-syll] > Vː[+son,-syll]"),
    ],
)
def test_apply_asca_group_mappings_to_string(input, expected, fx_sample_group_mappings):
    assert (
        apply_asca_group_mappings_to_string(input, fx_sample_group_mappings) == expected
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Tʃ > P:[-voice]P",
            "P:[-voice]ʃ > C:[+labial]:[-voice]C:[+labial]",
        ),
        (
            "{Tʃ,Tʃʷ} > P:[-voice]P",
            "{P:[-voice]ʃ,P:[-voice]ʃʷ} > C:[+labial]:[-voice]C:[+labial]",
        ),
        (
            "C:[+front,+hi,-lo] > Tʃ",
            "C:[+front,+hi,-lo] > P:[-voice]ʃ",
        ),
        (
            "P:[-voice]P Tʃ Tʃʷ C:[-front,+back,+hi,-lo] > P:[-voice][-place] P:[-voice]P Tʂ Tʃ",
            (
                "C:[+labial]:[-voice]C:[+labial] P:[-voice]ʃ P:[-voice]ʃʷ C:[-front,+back,+hi,-lo] > "
                "C:[+labial]:[-voice][-place] C:[+labial]:[-voice]C:[+labial] P:[-voice]ʂ P:[-voice]ʃ"
            ),
        ),
    ],
)
def test_apply_asca_group_mappings_class_letter_before_ipa_tail(
    text, expected, fx_sample_group_mappings
):
    assert (
        apply_asca_group_mappings_to_string(text, fx_sample_group_mappings) == expected
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("V3R", "V3[+son,-syll]"),
        ("(C,0)U", "(C,0)%"),
        ("#_(j)B", "#_(j)V:[+back]"),
        ("…U:[+stress]", "…%:[+stress]"),
        ("ʔR", "ʔ[+son,-syll]"),
        ("çT", "çP:[-voice]"),
        ("_%U(%,0)#", "_%%(%,0)#"),
        ("Eβu", "V:[+front]βu"),
        ("Bʱ", "V:[+back]ʱ"),
        ("{D,Dʱ}", "{P:[+voice],P:[+voice]ʱ}"),
        ("UŋA", "%ŋO:[+delrel]"),
        ("R…R", "[+son,-syll]…[+son,-syll]"),
        ("sTP", "sP:[-voice]C:[+labial]"),
        ("nQ", "n{C:[-front,+back,-hi,-lo],[+click]}"),
        ("hR", "h[+son,-syll]"),
        ("C₁", "C₁"),
        ("S₁", "S₁"),
    ],
)
def test_apply_asca_group_mappings_boundary_and_unglued(
    text, expected, fx_sample_group_mappings
):
    assert (
        apply_asca_group_mappings_to_string(text, fx_sample_group_mappings) == expected
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("EːBː Eːaː", "V:[+front]ːV:[+back]ː V:[+front]ːaː"),
        ("Eː{u,o}ː Eːaː", "V:[+front]ː{u,o}ː V:[+front]ːaː"),
        ("Dː Rː", "P:[+voice]ː [+son,-syll]ː"),
        ("eː{Bː,i(ː)}", "eː{V:[+back]ː,i(ː)}"),
        ("Uː Oː", "%ː Oː"),
        ("Kç", "C:[-front,+back,+hi,-lo]ç"),
    ],
)
def test_apply_asca_group_mappings_residual_length_and_cedilla(
    text, expected, fx_sample_group_mappings
):
    assert (
        apply_asca_group_mappings_to_string(text, fx_sample_group_mappings) == expected
    )


def test_expand_grouping_letter_leaves_unmapped_non_native_letters():
    assert (
        expand_grouping_letter("X", {"K": "C:[-front,+back,+hi,-lo]"}, labial=False)
        == "X"
    )
    assert (
        expand_grouping_letter("X", {"K": "C:[-front,+back,+hi,-lo]"}, labial=True)
        == "X"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("R̊H", "C:[+syl]C:[+laryngeal]"),
        ("N̩H", "N:[+syl]C:[+laryngeal]"),
        ("C̣H", "C:[+cor]C:[+laryngeal]"),
        ("ḰH", "C:[+front]C:[+laryngeal]"),
        ("KʷH", "K:[+labial]C:[+laryngeal]"),
        ("R̊R", "C:[+syl]C:[+son]"),
        ("R̊Hʷ", "C:[+syl]C:[+laryngeal,+round]"),
        ("R̊H(ʷ)", "C:[+syl]{C:[+laryngeal,+round],C:[+laryngeal]}"),
        ("KʷHʷ", "K:[+labial]C:[+laryngeal,+round]"),
    ],
)
def test_apply_asca_group_mappings_after_marked_class_letter(text, expected):
    mappings = {
        "C̣": "C:[+cor]",
        "H": "C:[+laryngeal]",
        "Ḱ": "C:[+front]",
        "Kʷ": "K:[+labial]",
        "N̩": "N:[+syl]",
        "R": "C:[+son]",
        "R̊": "C:[+syl]",
    }
    assert apply_asca_group_mappings_to_string(text, mappings) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Kʷ", "K:[+labial]"),
        ("{K(ʷ),s}_", "{K:[+labial],K,s}_"),
        ("Qʷ", "Q:[+round]"),
    ],
)
def test_apply_asca_group_mappings_native_grouping_labialized(text, expected):
    mappings = {"Kʷ": "K:[+labial]"}
    assert apply_asca_group_mappings_to_string(text, mappings) == expected

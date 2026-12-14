"""Parse-time length ``ː`` → ``+long`` (task 0061)."""

import pytest

from conlanger.ingest.utils.length_marks import normalize_index_length_marks


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("aː", "a[+long]"),
        ("Vː", "V[+long]"),
        ("tsː", "ts[+long]"),
        ("pˑ", "p[+long]"),
        ("VNC → VːC[+voiced]", "VNC → V[+long]C[+voiced]"),
        ("{e,ɤ}ː", "{e,ɤ}[+long]"),
        ("C_C{ː,C}V", "C_C{V[+long],C}V"),
        ("0ː", "0[+long]"),
        ("V[+stress]ː", "V[+stress, +long]"),
        ("V:[+stress]ː", "V:[+stress, +long]"),
        ("P[- voice]ː", "P[- voice, +long]"),
        ("s:[+long]ː", "s:[+long]"),
        ("Vː[tone:35]", "V[+long][tone:35]"),
        ("%ː", "%[+long]"),
        ("a[+long]ː", "a[+long]"),
        ("sːː", "s[+long]"),
        ("a(ː) → e(ː)", "a(+long) → e(+long)"),
        ("e(ː,j)", "e(+long,j)"),
        ("V3(ː)ʔ", "V3(+long)ʔ"),
        ("_{i,e(ː),a}", "_{i,e(+long),a}"),
        ("a", "a"),
        ("", ""),
    ],
)
def test_normalize_index_length_marks(text, expected):
    assert normalize_index_length_marks(text) == expected


def test_normalize_index_length_marks_holdouts_match_compile():
    assert normalize_index_length_marks("1:[+stress] ː2") == "1:[+stress] ː2"
    assert (
        normalize_index_length_marks(
            "{V:[+stress](C)(C)V:[+long],Vː:[+stress](C)(C)V:[+long]}"
        )
        == "{V:[+stress](C)(C)V:[+long],Vː:[+stress](C)(C)V:[+long]}"
    )

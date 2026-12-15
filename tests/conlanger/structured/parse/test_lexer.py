"""Tests for ``conlanger.structured.parse.lexer``."""

from __future__ import annotations

from conlanger.structured.parse.lexer import (
    CharKind,
    char_kind,
    consumes_literal_grapheme,
    is_class_letter,
    is_modifier_only_optional,
)


def test_lexer_helpers() -> None:
    assert is_class_letter("C")
    assert not is_class_letter("c")
    assert is_modifier_only_optional("ː")
    assert not is_modifier_only_optional("d")
    assert consumes_literal_grapheme("dz", 0) == 2
    assert consumes_literal_grapheme("s₃", 0) == 2
    assert consumes_literal_grapheme("aC", 0) == 1
    assert consumes_literal_grapheme("ʃa", 0) == 2
    assert char_kind("#", 0).name == "BOUNDARY"
    assert char_kind("", 0) is CharKind.END
    assert char_kind("ab", 3) is CharKind.END

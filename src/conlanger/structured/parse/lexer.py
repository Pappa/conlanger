"""Token helpers for Index rule surface parsing."""

from __future__ import annotations

import unicodedata
from enum import Enum, auto

from conlanger.structured.models.segments import SUBSCRIPT_BY_MARK

# Uppercase ASCII class letters (Index inventory; spike 0058 Q1 #18).
_CLASS_LETTERS = frozenset("BCDEFKLNOPRSTUV")


class CharKind(Enum):
    BOUNDARY = auto()
    FOCUS = auto()
    NULL = auto()
    SET_OPEN = auto()
    OPT_OPEN = auto()
    CLASS = auto()
    LITERAL = auto()
    END = auto()


def is_class_letter(char: str) -> bool:
    return len(char) == 1 and char in _CLASS_LETTERS


def char_kind(text: str, index: int) -> CharKind:
    if index >= len(text):
        return CharKind.END
    char = text[index]
    if char in "#$%":
        return CharKind.BOUNDARY
    if char == "_":
        return CharKind.FOCUS
    if char in "∅Ø":
        return CharKind.NULL
    if char == "{":
        return CharKind.SET_OPEN
    if char == "(":
        return CharKind.OPT_OPEN
    if is_class_letter(char):
        return CharKind.CLASS
    return CharKind.LITERAL


_MODIFIER_CHARS = frozenset("ːʷʲˤʰʼ'’")

# IPA / index spelling continuation inside a literal grapheme cluster.
_SUBSCRIPT_CHARS = "₀₁₂₃₄₅₆₇₈₉ₓₙₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥ"
# Subscripts the grammar classifies (series, slot, identity, collective, nth).
_CLASSIFIED_SUBSCRIPTS = frozenset(SUBSCRIPT_BY_MARK)

_LITERAL_CONTINUE = (
    "abcdefghijklmnopqrstuvwxyzæøœɑɛɪɔʊəɨʉɯɤɐɒʌɜɞɶʃʒθðŋɲɬɣʁħʕʔɡɟɢɴ0123456789₊₋͡"
)


def is_combining_mark(char: str) -> bool:
    """True for Unicode marks that attach to the preceding base letter."""
    return unicodedata.category(char).startswith("M")


def consumes_literal_grapheme(text: str, start: int) -> int:
    """Return end index (exclusive) for one literal ``value`` at ``start``."""
    index = start
    length = len(text)
    while index < length:
        kind = char_kind(text, index)
        if kind not in {CharKind.LITERAL, CharKind.CLASS}:
            break
        if kind == CharKind.CLASS:
            break
        if text[index] in _CLASSIFIED_SUBSCRIPTS:
            break
        index += 1
        while index < length and is_combining_mark(text[index]):
            index += 1
        while index < length and text[index] in _MODIFIER_CHARS:
            index += 1
        while index < length and is_combining_mark(text[index]):
            index += 1
        while (
            index < length
            and text[index] in _SUBSCRIPT_CHARS
            and text[index] not in _CLASSIFIED_SUBSCRIPTS
        ):
            index += 1
        if index < length and text[index] in _CLASSIFIED_SUBSCRIPTS:
            break
        if index < length and text[index] in _LITERAL_CONTINUE:
            continue
        if index < length and char_kind(text, index) == CharKind.LITERAL:
            peek = text[index]
            if peek.isalpha() or peek in "ʃʒθðŋɲɬɣʁħʕʔɡɟɢɴæøœ":
                continue
        break
    return index


def is_modifier_only_optional(inner: str) -> bool:
    stripped = inner.strip()
    return bool(stripped) and all(ch in _MODIFIER_CHARS for ch in stripped)

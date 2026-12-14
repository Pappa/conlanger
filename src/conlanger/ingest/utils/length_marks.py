"""Parse-time Index length ``ː`` → distinctive feature ``+long`` (task 0061).

Maps suffix length marks and optional ``(ː)`` to applier-neutral bracket notation
(``segment[+long]``, ``(+long)``) on **stages** and env/exception ``context``.
Hold-outs mirror compile ``length_marks`` (Iroquoian stress meta, ``Vː:[+stress]``).
"""

from __future__ import annotations

import re

_IPA_MODIFIER = r"[\u02B0-\u02B8\u02BC\u02D1\u02E4\u0300-\u036F]"
IPA_SEGMENT = (
    r"[a-zA-Z\u00C0-\u024F\u0250-\u02AF\u1D00-\u1DBF\u0370-\u03FF]+"
    rf"(?:{_IPA_MODIFIER})*"
)

_LENGTH = "\u02d0"
_HALF_LENGTH = "\u02d1"
_IPA_SEGMENT = IPA_SEGMENT

_GROUPING_LENGTH_RE = re.compile(r"([A-Z])" + re.escape(_LENGTH) + r"(?!:)")
_REF_LENGTH_RE = re.compile(r"(\d)" + re.escape(_LENGTH))
_SEGMENT_LENGTH_RE = re.compile(rf"({_IPA_SEGMENT}){re.escape(_LENGTH)}(?!:)")
_SEGMENT_HALF_LENGTH_RE = re.compile(rf"({_IPA_SEGMENT}){re.escape(_HALF_LENGTH)}(?!:)")
_SET_SUFFIX_LENGTH_RE = re.compile(r"\}" + re.escape(_LENGTH))
_DOUBLE_LONG_RE = re.compile(r"(\[\+long\]|:\[\+long\])" + re.escape(_LENGTH))
_BARE_SET_LENGTH_RE = re.compile(rf"(^|,)\s*{re.escape(_LENGTH)}(?=,|$)")
_POST_BRACKET_SUFFIX_LENGTH_RE = re.compile(r"(\[[^\]]+)\]" + re.escape(_LENGTH))
_POST_COLON_MATRIX_SUFFIX_LENGTH_RE = re.compile(r"(:\[[^\]]+)\]" + re.escape(_LENGTH))
_SYLLABLE_LENGTH_RE = re.compile(r"%" + re.escape(_LENGTH))
_COMPLEX_STRESSED_V_LONG_RE = re.compile(
    rf"({IPA_SEGMENT}:{re.escape(_LENGTH)}:\[[^\]]+\])"
)

_OPTIONAL_LENGTH_PAREN_RE = re.compile(r"\(" + re.escape(_LENGTH) + r"\)")
_OPTIONAL_LENGTH_COMMA_RE = re.compile(r"\(" + re.escape(_LENGTH) + r",")


def _has_explicit_long(token: str) -> bool:
    return "+long" in token


def _attach_long_to_index_host(host: str) -> str:
    if _has_explicit_long(host):
        return host
    bracket = re.fullmatch(rf"(({IPA_SEGMENT}))\[([^\]]+)\](.*)", host)
    if bracket is not None:
        seg, inner, tail = bracket.groups()
        return f"{seg}[{inner}, +long]{tail}"
    colon = re.fullmatch(r"([A-Z]:\[[^\]]+\])(.*)", host)
    if colon is not None:
        features, tail = colon.groups()
        return f"{features[:-1]}, +long]{tail}"
    return f"{host}[+long]"


def _replace_segment_length(match: re.Match[str]) -> str:
    host = match.group(1)
    return _attach_long_to_index_host(host)


def _merge_bracket_suffix_long(match: re.Match[str]) -> str:
    inner = match.group(1)
    if "+long" in inner:
        return f"{inner}]"
    return f"{inner}, +long]"


def _merge_colon_matrix_suffix_long(match: re.Match[str]) -> str:
    inner = match.group(1)
    if "+long" in inner:
        return f"{inner}]"
    return f"{inner}, +long]"


def _expand_bare_length_in_sets(text: str) -> str:
    if _LENGTH not in text:
        return text

    def repl(match: re.Match[str]) -> str:
        inner = _BARE_SET_LENGTH_RE.sub(r"\1V[+long]", match.group(1))
        return "{" + inner + "}"

    return re.sub(r"\{([^}]*)\}", repl, text)


def _normalize_optional_length_parentheses(text: str) -> str:
    if _LENGTH not in text:
        return text
    text = _OPTIONAL_LENGTH_COMMA_RE.sub("(+long,", text)
    return _OPTIONAL_LENGTH_PAREN_RE.sub("(+long)", text)


def normalize_index_length_marks(text: str) -> str:
    """Map Index ``ː`` / ``(ː)`` length notation to ``+long`` feature matrices."""
    if not text or (_LENGTH not in text and _HALF_LENGTH not in text):
        return text
    text = _normalize_optional_length_parentheses(text)
    if _LENGTH not in text and _HALF_LENGTH not in text:
        return text
    text = _COMPLEX_STRESSED_V_LONG_RE.sub(r"\1", text)
    text = _GROUPING_LENGTH_RE.sub(lambda m: f"{m.group(1)}[+long]", text)
    text = _REF_LENGTH_RE.sub(lambda m: f"{m.group(1)}[+long]", text)
    text = _SEGMENT_HALF_LENGTH_RE.sub(_replace_segment_length, text)
    text = _DOUBLE_LONG_RE.sub(r"\1", text)
    text = _POST_COLON_MATRIX_SUFFIX_LENGTH_RE.sub(
        _merge_colon_matrix_suffix_long, text
    )
    text = _POST_BRACKET_SUFFIX_LENGTH_RE.sub(_merge_bracket_suffix_long, text)
    text = _SEGMENT_LENGTH_RE.sub(_replace_segment_length, text)
    text = _SYLLABLE_LENGTH_RE.sub("%[+long]", text)
    text = _SET_SUFFIX_LENGTH_RE.sub("}[+long]", text)
    text = _expand_bare_length_in_sets(text)
    text = _DOUBLE_LONG_RE.sub(r"\1", text)
    return text

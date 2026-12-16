"""Pure Index env/exception prose normalizers (no parse-model imports).

Structured parse and legacy ingest both call these. The ingest wrappers stay
next to ``IndexRule``; this module is the shared string behaviour.
"""

from __future__ import annotations

import re
from typing import Any

from conlanger.utils.transform_fields import normalize_medial_env_field

_FINAL_SYLLABLE_ENV = "U#"
_FINAL_SYLLABLE_RE = re.compile(
    r"^(?:in\s+)?(?:final\s+syllables?|syllable[- ]finally|syllable[- ]final)\s*$",
    re.IGNORECASE,
)
_UNSTRESSED_SYLLABLES_RE = re.compile(
    r"^(?:in\s+)?unstressed\s+syllables?\s*$",
    re.IGNORECASE,
)
_STRESSED_SYLLABLES_RE = re.compile(
    r"^(?:in\s+)?stressed\s+syllables?\s*$",
    re.IGNORECASE,
)
_STRESSED_MONOSYLLABLE_RE = re.compile(
    r"^(?:in\s+)?accented\s+or\s+stressed\s+monosyllables?\s*$",
    re.IGNORECASE,
)
_NOT_UNIVERSAL_RE = re.compile(r"^\(?not\s+universal\??\)?\s*$", re.IGNORECASE)

_BARE_MATRIX_RE = re.compile(r"^\[(?P<inner>[^\]]+)\]$")
_UNSTRESSED_PENULT_RE = re.compile(
    r"^(?:in\s+the\s+)?(?:the\s+)?unstressed\s+penult\s*$",
    re.IGNORECASE,
)
_UTTERANCE_INITIALLY_RE = re.compile(r"^utterance-initially\s*$", re.IGNORECASE)
_BEFORE_MODAL_SUFFIXES_RE = re.compile(r"^before\s+modal\s+suffixes\s*$", re.IGNORECASE)
_SHORT_ONLY_RE = re.compile(r"^short\s+only\s*$", re.IGNORECASE)
_SYLLABLES_WITH_RE = re.compile(r"^syllables\s+with\s+.+$", re.IGNORECASE)
_IF_NOT_STRESSED_RE = re.compile(
    r"^if\s+the\s+\*(?P<seg>\S+)\s+is\s+not\s+stressed\s*$",
    re.IGNORECASE,
)
_IF_IN_SAME_SYLLABLE_RE = re.compile(
    r"^if\s+/?(?P<seg>[^/\s]+)/?\s+is\s+present\s+in\s+the\s+same\s+syllable\s*$",
    re.IGNORECASE,
)
_MATRIX_COMMA_PROSE_RE = re.compile(r"^(\[[^\]]+\]),\s*(?P<prose>.+)$")
_STRESS_USUALLY_WHEN_PREFIX_RE = re.compile(
    r"^\[\+stress\],\s*usually\s+when\s+(?P<env>.+)$",
    re.IGNORECASE,
)
_TRAILING_WHERE_CLAUSE_RE = re.compile(
    r"^(?P<env>.+?),\s*where\s+.+$",
    re.IGNORECASE,
)
_VAGUE_BARE_ENV_RE = re.compile(
    r"^(?:by\s+analogy\s+in\s+some\s+cases|the\s+name\s+of\s+the\s+river|"
    r"a\s+few\s+data\s+sets|something\s+to\s+do\s+with.+)$",
    re.IGNORECASE,
)

_SET_RE = r"\{[^}]+\}"
_SEGMENT_RE = r"\S+"
_SEGMENT_WITH_FEATURE_RE = r"\w\[[^]]+\]"
_PAREN_SEGMENT_RE = r"\w?\([^)]+\)"
_SYLLABLE_RE = r"(#U|U#)"
_ADJACENT_TO_RE = r"adjacent\s+to"
_NEAR_RE = r"near"
_IN_RE = r"in"
_COMPOUND_STRUCTURAL_IN_SYLLABLE_EDGE_RE = re.compile(
    r"^(?P<context>.+?)\s+in\s+(?P<target>#U|U#|#%|%#)\s*$",
    re.IGNORECASE,
)
_NEIGHBOUR_TARGETS = (
    _SET_RE,
    _SEGMENT_WITH_FEATURE_RE,
    _PAREN_SEGMENT_RE,
    _SEGMENT_RE,
    _SYLLABLE_RE,
)
_NEIGHBOUR_RELATIONS = (
    ("adjacent_to", _ADJACENT_TO_RE),
    ("near", _NEAR_RE),
    ("in", _IN_RE),
)
_PENULT_RE = re.compile(r"^penult\s*$", re.IGNORECASE)

PositionMap = dict[str, bool | str]


def normalize_bare_prose_position_env(
    text: str,
) -> tuple[str, list[str], dict[str, Any]]:
    """Normalize bare Index position prose env phrases to Index project env strings."""
    if not text:
        return text, [], {}
    stripped = text.strip()
    flags: dict[str, Any] = {}
    captures: list[str] = []

    if _FINAL_SYLLABLE_RE.match(stripped):
        return _FINAL_SYLLABLE_ENV, [stripped], flags

    if _UNSTRESSED_SYLLABLES_RE.match(stripped):
        return "U[-stress]", [stripped], flags

    if _STRESSED_SYLLABLES_RE.match(stripped):
        return "U[+stress]", [stripped], flags

    if _STRESSED_MONOSYLLABLE_RE.match(stripped):
        return "#U[+stress]#", [stripped], flags

    if _NOT_UNIVERSAL_RE.match(stripped):
        flags["sporadic"] = True
        return "_", [stripped], flags

    return text, captures, flags


def normalize_prose_conditional_env_field(
    text: str,
) -> tuple[str, list[str], dict[str, Any], str | None]:
    """Normalize prose conditional env; return optional bare matrix for input merge."""
    if not text:
        return text, [], {}, None
    stripped = text.strip()
    flags: dict[str, Any] = {}
    captures: list[str] = []
    input_matrix: str | None = None

    match = _STRESS_USUALLY_WHEN_PREFIX_RE.match(stripped)
    if match:
        captures.append(stripped[: match.start("env")].strip().rstrip(","))
        stripped = match.group("env").strip()
        input_matrix = "[+stress]"

    match = _MATRIX_COMMA_PROSE_RE.match(stripped)
    if match:
        matrix = match.group(1)
        captures.append(match.group("prose").strip())
        stripped = matrix
        if _BARE_MATRIX_RE.fullmatch(matrix):
            input_matrix = input_matrix or matrix

    if _UNSTRESSED_PENULT_RE.match(stripped):
        captures.append(stripped)
        return "%_", captures, flags, input_matrix

    if _UTTERANCE_INITIALLY_RE.match(stripped):
        return "#_", [stripped], flags, input_matrix

    if _BEFORE_MODAL_SUFFIXES_RE.match(stripped):
        return "_$", [stripped], flags, input_matrix

    if _SHORT_ONLY_RE.match(stripped):
        return "_", [stripped], flags, input_matrix

    if _SYLLABLES_WITH_RE.match(stripped):
        return "_", [stripped], flags, input_matrix

    match = _IF_NOT_STRESSED_RE.match(stripped)
    if match:
        seg = match.group("seg")
        captures.append(stripped)
        return f"_ *{seg}[-stress]", captures, flags, input_matrix

    match = _IF_IN_SAME_SYLLABLE_RE.match(stripped)
    if match:
        flags["sporadic"] = True
        return "_", [stripped], flags, input_matrix

    match = _TRAILING_WHERE_CLAUSE_RE.match(stripped)
    if match:
        captures.append(stripped[match.end("env") :].strip().lstrip(","))
        stripped = match.group("env").rstrip()

    if _VAGUE_BARE_ENV_RE.match(stripped):
        flags["sporadic"] = True
        return "_", [stripped], flags, input_matrix

    if _BARE_MATRIX_RE.fullmatch(stripped):
        input_matrix = input_matrix or stripped

    return stripped, captures, flags, input_matrix


def _compile_patterns_for_neighbour_targets():
    return [
        (
            relation,
            [
                re.compile(rf"^{relation_pattern}\s+({pattern})\s*$", re.IGNORECASE)
                for pattern in _NEIGHBOUR_TARGETS
            ],
        )
        for relation, relation_pattern in _NEIGHBOUR_RELATIONS
    ]


def _extract_neighbour_target(stripped: str) -> tuple[str, str] | tuple[None, None]:
    for relation, patterns in _compile_patterns_for_neighbour_targets():
        for pattern in patterns:
            match = pattern.match(stripped)
            if match:
                return relation, match.group(1)
    return None, None


def _extract_structural_in_syllable_edge(
    stripped: str,
) -> tuple[str, PositionMap] | None:
    match = _COMPOUND_STRUCTURAL_IN_SYLLABLE_EDGE_RE.match(stripped)
    if match is None:
        return None
    context = match.group("context").strip()
    if context.lower() == "in":
        return None
    return context, {"in": match.group("target")}


def extract_position_from_context(
    text: str,
) -> tuple[str | None, PositionMap]:
    """Parse neighbour / medial prose from one env or exception context string."""
    if not text:
        return text, {}
    stripped = text.strip()
    if not stripped:
        return None, {}

    normalized, is_medial = normalize_medial_env_field(stripped)
    if is_medial:
        return normalized or None, {"medial": True}

    compound = _extract_structural_in_syllable_edge(stripped)
    if compound is not None:
        context, position = compound
        return context, position

    relation, target = _extract_neighbour_target(stripped)
    if relation and target:
        return None, {relation: target}

    return text, {}


def penult_position(text: str) -> tuple[str | None, PositionMap, list[str]]:
    """Bare ``penult`` exception/env text → position flag and a comment capture."""
    stripped = text.strip()
    if not _PENULT_RE.fullmatch(stripped):
        return text, {}, []
    return None, {"penult": True}, [stripped]

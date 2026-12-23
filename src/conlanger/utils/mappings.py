"""Feature-mapping model and matrix feature renames for parse and compile."""

from __future__ import annotations

import re
from collections.abc import Mapping

from conlanger.utils.models import FrozenStrictModel


class FeatureMapping(FrozenStrictModel):
    index_feature: str
    mapping_kind: str
    asca_target: str
    host: str = ""
    confidence: str = ""
    notes: str = ""


def project_feature_inner(inner: str, mappings: Mapping[str, FeatureMapping]) -> str:
    """Rewrite Index names inside one matrix interior (no surrounding brackets)."""
    if not inner or not mappings:
        return inner
    names = sorted(mappings, key=len, reverse=True)
    feature_re = re.compile(
        r"([+-])\s*(" + "|".join(re.escape(name) for name in names) + r")(?![a-zA-Z])"
    )

    def replace_polarity_and_name(match: re.Match[str]) -> str:
        polarity, index_name = match.group(1), match.group(2)
        mapping = mappings[index_name]
        if mapping.mapping_kind == "bundle":
            return mapping.asca_target
        if mapping.mapping_kind == "tone":
            # ASCA tone is `[tone:N]` only — never ± (ticket 62).
            if polarity != "+":
                return match.group(0)
            return f"tone:{mapping.asca_target}"
        if mapping.mapping_kind == "rename":
            return f"{polarity}{mapping.asca_target}"
        if mapping.mapping_kind in ("rename_invert", "rename_polarity"):
            flipped = "-" if polarity == "+" else "+"
            return f"{flipped}{mapping.asca_target}"
        return match.group(0)

    return feature_re.sub(replace_polarity_and_name, inner)


def normalize_feature_matrices_in_field(
    text: str,
    mappings: Mapping[str, FeatureMapping],
) -> str:
    """Replace Index matrix feature names inside ``[...]`` with ASCA targets."""
    if not text or not mappings:
        return text
    return re.sub(
        r"\[([^\]]*)\]",
        lambda match: f"[{project_feature_inner(match.group(1), mappings)}]",
        text,
    )


def merge_matrix_inners(inner_a: str, inner_b: str) -> str:
    """Join two matrix interiors into one comma-separated interior."""
    left = inner_a.strip().rstrip(",")
    right = inner_b.strip()
    if not left:
        return right
    if not right:
        return left
    return f"{left}, {right}"

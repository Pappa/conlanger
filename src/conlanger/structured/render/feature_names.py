"""Project Index feature names to legacy parse spellings at the render seam."""

from __future__ import annotations

import re
from collections.abc import Mapping

from conlanger.structured.config.models import FeatureMapping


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

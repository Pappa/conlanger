"""Load structured index YAML as a legacy-shaped document (string ``stages``).

Consumers that still expect the legacy ``index_diachronica.yml`` shape (compile,
fixture sampling, notebooks) read the structured source of truth through this.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.io import load_structured_index
from conlanger.structured.render.legacy_strings import (
    structured_index_to_legacy_document,
)


def load_legacy_document(path: Path) -> dict[str, Any]:
    """Read structured YAML at ``path`` and render it to the legacy document shape.

    Feature names are projected with the shared parser config mappings.
    """
    structured = load_structured_index(path.read_text(encoding="utf-8"))
    return structured_index_to_legacy_document(
        structured, feature_mappings=load_parser_config().feature_mappings
    )

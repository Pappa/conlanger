"""Load the typed index YAML as a legacy-shaped document (string ``stages``).

Consumers that expect string ``stages`` (compile, fixture sampling, notebooks)
read ``index_diachronica.yml`` through this.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from conlanger.parse.config.loaders import load_parser_config
from conlanger.parse.io import load_rule_index
from conlanger.parse.render.legacy_strings import (
    structured_index_to_legacy_document,
)


def load_legacy_document(path: Path) -> dict[str, Any]:
    """Read rule index YAML at ``path`` and render it to the legacy document shape.

    Feature names are projected with the shared parser config mappings.
    """
    index = load_rule_index(path.read_text(encoding="utf-8"))
    return structured_index_to_legacy_document(
        index, feature_mappings=load_parser_config().feature_mappings
    )

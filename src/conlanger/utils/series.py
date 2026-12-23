"""Section-index ancestry shared by parse and compile section mappings."""

from __future__ import annotations


def section_index_prefixes(section_index: str) -> list[str]:
    """Return the section's ancestors and itself, shortest first."""
    parts = [part for part in section_index.split(".") if part]
    return [".".join(parts[:index]) for index in range(1, len(parts) + 1)]

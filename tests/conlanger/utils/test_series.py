"""Tests for section-index ancestry."""

from __future__ import annotations

from conlanger.utils.series import section_index_prefixes


def test_section_index_prefixes_shortest_first():
    assert section_index_prefixes("6.1.2.1") == ["6", "6.1", "6.1.2", "6.1.2.1"]


def test_section_index_prefixes_empty_index():
    assert section_index_prefixes("") == []

"""Paths to small rule index corpus slices under ``tests/fixtures/rule_index/``.

The ``render_golden_slice_*`` files hold the 11 ``GOLDEN_RULE_IDS`` rules from
``test_surface_parse_golden`` (~7 KB total). Regenerate from the committed corpus
with the extraction snippet in ``tests/fixtures/rule_index/README`` (if present)
or by re-slicing ``index_diachronica`` HTML/YAML for those rule ids; keep the
``source`` fields aligned with ``render_golden_slice.html`` sourcelines.
"""

from __future__ import annotations

from pathlib import Path

RULE_INDEX_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "rule_index"

RENDER_GOLDEN_SLICE_STRINGS_YAML = (
    RULE_INDEX_FIXTURES / "render_golden_slice_strings.yml"
)
RENDER_GOLDEN_SLICE_INDEX_YAML = RULE_INDEX_FIXTURES / "render_golden_slice_index.yml"
RENDER_GOLDEN_SLICE_HTML = RULE_INDEX_FIXTURES / "render_golden_slice.html"
SURFACE_PARSE_GOLDEN_RULES_YAML = RULE_INDEX_FIXTURES / "surface_parse_golden_rules.yml"
COMPILE_FANOUT_GOLDEN_INDEX_YAML = (
    RULE_INDEX_FIXTURES / "compile_fanout_golden_index.yml"
)

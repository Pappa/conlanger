"""Paths to small structured-rule corpus slices under ``tests/fixtures/structured/``.

The ``render_golden_slice_*`` files hold the 11 ``GOLDEN_RULE_IDS`` rules from
``test_surface_parse_golden`` (~7 KB total). Regenerate from the committed corpus
with the extraction snippet in ``tests/fixtures/structured/README`` (if present)
or by re-slicing ``index_diachronica`` HTML/YAML for those rule ids; keep legacy
``source`` fields aligned with ``render_golden_slice.html`` sourcelines.
"""

from __future__ import annotations

from pathlib import Path

STRUCTURED_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "structured"

RENDER_GOLDEN_SLICE_LEGACY_YAML = STRUCTURED_FIXTURES / "render_golden_slice_legacy.yml"
RENDER_GOLDEN_SLICE_STRUCTURED_YAML = (
    STRUCTURED_FIXTURES / "render_golden_slice_structured.yml"
)
RENDER_GOLDEN_SLICE_HTML = STRUCTURED_FIXTURES / "render_golden_slice.html"
SURFACE_PARSE_GOLDEN_RULES_YAML = STRUCTURED_FIXTURES / "surface_parse_golden_rules.yml"
COMPILE_FANOUT_GOLDEN_STRUCTURED_YAML = (
    STRUCTURED_FIXTURES / "compile_fanout_golden_structured.yml"
)

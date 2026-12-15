"""Default paths for the structured rules pipeline (isolated from ``pipeline_defaults``)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

DEFAULT_HTML = ROOT / "data" / "diachronica" / "index_diachronica.html"
DEFAULT_LEGACY_YAML = ROOT / "data" / "diachronica" / "index_diachronica.yml"
DEFAULT_STRUCTURED_YAML = (
    ROOT / "data" / "diachronica" / "index_diachronica_structured.yml"
)
DEFAULT_STRUCTURED_PARSE_DIR = ROOT / "diagnostics" / "structured" / "parse"

"""Parse Index Diachronica HTML into the typed, applier-neutral rule index YAML.

Parse-only: writes ``index_diachronica.yml`` and parse-time artifacts under
``diagnostics/parse/``. For compile validation and inventory, run
``compile_rules`` then ``validate_rules``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from conlanger.scripts.pipeline_defaults import (
    DEFAULT_HTML,
    DEFAULT_PARSE_DIR,
    DEFAULT_YAML,
    path_for_operator_message,
)
from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.io import dump_structured_index
from conlanger.structured.parse.html_source import (
    parse_html_tree,
    write_structured_parse_diagnostics,
)
from conlanger.utils.parsing import load_html_document


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--html", type=Path, default=DEFAULT_HTML)
    ap.add_argument("--yaml-out", type=Path, default=DEFAULT_YAML)
    ap.add_argument(
        "--parse-dir",
        type=Path,
        default=DEFAULT_PARSE_DIR,
        help="writes unparsed_rules.csv and manual mapping diagnostics",
    )
    args = ap.parse_args()

    if not args.html.is_file():
        print(f"ERROR: HTML not found at {args.html}", file=sys.stderr)
        return 1

    config = load_parser_config()
    html_root = load_html_document(args.html)
    parse_result = parse_html_tree(html_root, config, source_file=args.html.name)
    write_structured_parse_diagnostics(parse_result, args.parse_dir)

    args.yaml_out.parent.mkdir(parents=True, exist_ok=True)
    args.yaml_out.write_text(
        dump_structured_index(parse_result.document),
        encoding="utf-8",
    )

    for unused in parse_result.unmatched_manual_mappings:
        print(f"WARNING: unmatched manual mapping from={unused!r}", file=sys.stderr)
    for unused_id in parse_result.unmatched_corrections:
        print(
            f"WARNING: unmatched correction rule_id={unused_id!r}",
            file=sys.stderr,
        )

    total_rules = sum(
        len(section.rules)
        for section in parse_result.document.sections
        if section.rules
    )
    print(
        f"wrote {path_for_operator_message(args.yaml_out)} rules={total_rules} "
        f"typed_stages={parse_result.typed_stages_rule_count} "
        f"surface_unparsed={len(parse_result.unparsed_rules)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

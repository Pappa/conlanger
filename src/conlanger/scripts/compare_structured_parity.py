"""Compare legacy and structured rule-index pipelines (parity gates)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from conlanger.scripts.pipeline_defaults import DEFAULT_INVENTORY_DIR
from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.parity.inventory import (
    format_inventory_parity_summary,
    summarize_inventory_parity,
)
from conlanger.structured.parse.html_source import (
    parse_html_tree,
    write_structured_parse_diagnostics,
)
from conlanger.structured.parse.identity import (
    collect_legacy_identities,
    collect_structured_identities,
    compare_rule_identities,
)
from conlanger.structured.paths import (
    DEFAULT_HTML,
    DEFAULT_LEGACY_YAML,
    DEFAULT_STRUCTURED_INVENTORY_DIR,
    DEFAULT_STRUCTURED_PARSE_DIR,
    ROOT,
)
from conlanger.tools.index_io import read_cleaned_index
from conlanger.utils.parsing import load_html_document


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__
        + """

Gates:
  identity — ``rule_id``, section ``index``/``section``, ``raw``, ``source``, and
    ``status`` must match between legacy YAML and structured HTML parse (task 0065).
  inventory — row-key agreement in rule-inventory CSV splits vs legacy (summary only).
  compiled — (planned) per-rule ``asca_rules.yml`` byte identity in validate profile.
"""
    )
    ap.add_argument(
        "--html",
        type=Path,
        default=DEFAULT_HTML,
        help="Index Diachronica HTML input",
    )
    ap.add_argument(
        "--legacy-yaml",
        type=Path,
        default=DEFAULT_LEGACY_YAML,
        help="legacy oracle YAML from ``create_index``",
    )
    ap.add_argument(
        "--parse-dir",
        type=Path,
        default=DEFAULT_STRUCTURED_PARSE_DIR,
        help="structured parse diagnostics output directory",
    )
    ap.add_argument(
        "--legacy-inventory-dir",
        type=Path,
        default=DEFAULT_INVENTORY_DIR,
        help="legacy validate inventory directory",
    )
    ap.add_argument(
        "--structured-inventory-dir",
        type=Path,
        default=DEFAULT_STRUCTURED_INVENTORY_DIR,
        help="structured validate inventory directory",
    )
    ap.add_argument(
        "--gate",
        choices=("identity", "inventory", "all"),
        default="identity",
        help="parity gate to run",
    )
    args = ap.parse_args()

    run_identity = args.gate in {"identity", "all"}
    run_inventory = args.gate in {"inventory", "all"}

    if not run_identity:
        if not args.legacy_inventory_dir.is_dir():
            print(
                f"ERROR: legacy inventory dir not found at {args.legacy_inventory_dir}",
                file=sys.stderr,
            )
            return 1
        if not args.structured_inventory_dir.is_dir():
            print(
                "ERROR: structured inventory dir not found at "
                f"{args.structured_inventory_dir}",
                file=sys.stderr,
            )
            return 1
        summary = summarize_inventory_parity(
            args.legacy_inventory_dir,
            args.structured_inventory_dir,
        )
        print(format_inventory_parity_summary(summary))
        return 0

    if not args.html.is_file():
        print(f"ERROR: HTML not found at {args.html}", file=sys.stderr)
        return 1
    if not args.legacy_yaml.is_file():
        print(f"ERROR: legacy YAML not found at {args.legacy_yaml}", file=sys.stderr)
        return 1

    config = load_parser_config()
    html_root = load_html_document(args.html)
    parse_result = parse_html_tree(html_root, config, source_file=args.html.name)
    write_structured_parse_diagnostics(parse_result, args.parse_dir)

    legacy_doc = read_cleaned_index(args.legacy_yaml)
    legacy_rows = collect_legacy_identities(legacy_doc)
    structured_rows = collect_structured_identities(parse_result.document)
    mismatches = compare_rule_identities(legacy_rows, structured_rows)

    total = len(legacy_rows)
    mismatched_rule_ids = {m.rule_id for m in mismatches}
    matched_count = total - len(mismatched_rule_ids)
    rate = (100.0 * matched_count / total) if total else 100.0
    identity_ok = not mismatches

    rel_parse = (
        args.parse_dir.relative_to(ROOT)
        if args.parse_dir.is_relative_to(ROOT)
        else args.parse_dir
    )
    print(
        f"identity_gate={'PASS' if identity_ok else 'FAIL'} "
        f"rules={total} mismatches={len(mismatches)} match_rate={rate:.2f}% "
        f"parse_dir={rel_parse}"
    )
    if mismatches:
        print("first_mismatches:")
        for row in mismatches[:20]:
            print(
                f"  {row.rule_id} {row.field}: legacy={row.legacy!r} structured={row.structured!r}"
            )
        if len(mismatches) > 20:
            print(f"  ... and {len(mismatches) - 20} more")
        return 1

    if run_inventory:
        if not args.legacy_inventory_dir.is_dir():
            print(
                f"ERROR: legacy inventory dir not found at {args.legacy_inventory_dir}",
                file=sys.stderr,
            )
            return 1
        if not args.structured_inventory_dir.is_dir():
            print(
                "ERROR: structured inventory dir not found at "
                f"{args.structured_inventory_dir}",
                file=sys.stderr,
            )
            return 1
        summary = summarize_inventory_parity(
            args.legacy_inventory_dir,
            args.structured_inventory_dir,
        )
        print(format_inventory_parity_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

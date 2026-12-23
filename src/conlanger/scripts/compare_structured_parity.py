"""Compare legacy and structured rule-index pipelines (parity gates)."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from conlanger.scripts.pipeline_defaults import (
    DEFAULT_COMPILED_YAML,
    DEFAULT_INVENTORY_DIR,
)
from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.parity.gates import (
    DeviationLedger,
    evaluate_compiled_gate,
    evaluate_inventory_gate,
    format_compiled_gate,
    format_inventory_gate,
    load_deviation_ledger,
)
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
from conlanger.structured.parse.models import IdentityMismatch
from conlanger.structured.paths import (
    DEFAULT_HTML,
    DEFAULT_LEGACY_YAML,
    DEFAULT_PARITY_DEVIATION_LEDGER,
    DEFAULT_STRUCTURED_COMPILED_YAML,
    DEFAULT_STRUCTURED_INVENTORY_DIR,
    DEFAULT_STRUCTURED_PARSE_DIR,
    ROOT,
)
from conlanger.tools.index_io import read_cleaned_index
from conlanger.utils.parsing import load_html_document

_IDENTITY_MISMATCH_PRINT_LIMIT = 20


def identity_match_rate(
    mismatches: Sequence[IdentityMismatch],
    total_rules: int,
) -> float:
    mismatched_rule_ids = {m.rule_id for m in mismatches}
    matched_count = total_rules - len(mismatched_rule_ids)
    return (100.0 * matched_count / total_rules) if total_rules else 100.0


def format_identity_gate_line(
    *,
    mismatches: Sequence[IdentityMismatch],
    total_rules: int,
    parse_dir: Path,
) -> str:
    rate = identity_match_rate(mismatches, total_rules)
    identity_ok = not mismatches
    rel_parse = (
        parse_dir.relative_to(ROOT) if parse_dir.is_relative_to(ROOT) else parse_dir
    )
    return (
        f"identity_gate={'PASS' if identity_ok else 'FAIL'} "
        f"rules={total_rules} mismatches={len(mismatches)} match_rate={rate:.2f}% "
        f"parse_dir={rel_parse}"
    )


def format_identity_mismatch_report(
    mismatches: Sequence[IdentityMismatch],
    *,
    limit: int = _IDENTITY_MISMATCH_PRINT_LIMIT,
) -> list[str]:
    if not mismatches:
        return []
    lines = ["first_mismatches:"]
    for row in mismatches[:limit]:
        lines.append(
            f"  {row.rule_id} {row.field}: legacy={row.legacy!r} structured={row.structured!r}"
        )
    if len(mismatches) > limit:
        lines.append(f"  ... and {len(mismatches) - limit} more")
    return lines


def _emit_inventory_gate(
    legacy_dir: Path,
    structured_dir: Path,
    ledger: DeviationLedger,
) -> int:
    if not legacy_dir.is_dir():
        print(
            f"ERROR: legacy inventory dir not found at {legacy_dir}",
            file=sys.stderr,
        )
        return 1
    if not structured_dir.is_dir():
        print(
            f"ERROR: structured inventory dir not found at {structured_dir}",
            file=sys.stderr,
        )
        return 1
    summary = summarize_inventory_parity(legacy_dir, structured_dir)
    print(format_inventory_parity_summary(summary))
    result = evaluate_inventory_gate(legacy_dir, structured_dir, ledger)
    print(format_inventory_gate(result))
    return 0 if result.passed else 1


def _emit_compiled_gate(
    legacy_path: Path,
    structured_path: Path,
    ledger: DeviationLedger,
) -> int:
    if not legacy_path.is_file():
        print(
            f"ERROR: legacy compiled YAML not found at {legacy_path}",
            file=sys.stderr,
        )
        return 1
    if not structured_path.is_file():
        print(
            f"ERROR: structured compiled YAML not found at {structured_path}",
            file=sys.stderr,
        )
        return 1
    result = evaluate_compiled_gate(legacy_path, structured_path, ledger)
    print(format_compiled_gate(result))
    return 0 if result.passed else 1


def emit_identity_gate_result(
    *,
    mismatches: Sequence[IdentityMismatch],
    total_rules: int,
    parse_dir: Path,
) -> int:
    """Print identity gate summary and mismatch detail; return process exit code."""
    print(
        format_identity_gate_line(
            mismatches=mismatches,
            total_rules=total_rules,
            parse_dir=parse_dir,
        )
    )
    if mismatch_report := format_identity_mismatch_report(mismatches):
        for line in mismatch_report:
            print(line)
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__
        + """

Gates:
  identity — ``rule_id``, section ``index``/``section``, ``raw``, ``source``, and
    ``status`` must match between legacy YAML and structured HTML parse (task 0065).
  inventory — ≥95% row-key agreement in each rule-inventory CSV split, or an
    owner-approved deviation ledger covering every sub-threshold rule.
  compiled — ≥95% of rules have byte-identical ``asca_rules.yml`` entries
    (validate profile), or the same ledger covers every differing rule.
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
        "--legacy-compiled",
        type=Path,
        default=DEFAULT_COMPILED_YAML,
        help="legacy validate-profile ``asca_rules.yml``",
    )
    ap.add_argument(
        "--structured-compiled",
        type=Path,
        default=DEFAULT_STRUCTURED_COMPILED_YAML,
        help="structured validate-profile ``asca_rules.yml``",
    )
    ap.add_argument(
        "--ledger",
        type=Path,
        default=DEFAULT_PARITY_DEVIATION_LEDGER,
        help="deviation ledger; a waiver applies only to entries with owner_approved: true",
    )
    ap.add_argument(
        "--gate",
        choices=("identity", "inventory", "compiled", "all"),
        default="identity",
        help="parity gate to run",
    )
    args = ap.parse_args()
    ledger = load_deviation_ledger(args.ledger)

    run_identity = args.gate in {"identity", "all"}
    run_inventory = args.gate in {"inventory", "all"}
    run_compiled = args.gate in {"compiled", "all"}

    if not run_identity:
        exit_code = 0
        if run_inventory and _emit_inventory_gate(
            args.legacy_inventory_dir,
            args.structured_inventory_dir,
            ledger,
        ):
            exit_code = 1
        if run_compiled and _emit_compiled_gate(
            args.legacy_compiled,
            args.structured_compiled,
            ledger,
        ):
            exit_code = 1
        return exit_code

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
    if emit_identity_gate_result(
        mismatches=mismatches,
        total_rules=total,
        parse_dir=args.parse_dir,
    ):
        return 1

    exit_code = 0
    if run_inventory and _emit_inventory_gate(
        args.legacy_inventory_dir,
        args.structured_inventory_dir,
        ledger,
    ):
        exit_code = 1
    if run_compiled and _emit_compiled_gate(
        args.legacy_compiled,
        args.structured_compiled,
        ledger,
    ):
        exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

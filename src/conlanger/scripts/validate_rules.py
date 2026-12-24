"""Validate compiled rules YAML; write ASCA validation inventory.

Loads ``asca_rules.yml`` from disk and runs ASCA validation per compiled target.
Does not read the applier-neutral index or re-compile rules.
"""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from conlanger.appliers.asca import asca_supports_validate
from conlanger.compile.compiled_rules_yaml import read_compiled_rules_yaml
from conlanger.parse.config.loaders import (
    load_index_corrections,
    load_parser_config,
)
from conlanger.scripts.pipeline_defaults import (
    DEFAULT_COMPILED_YAML,
    DEFAULT_INVENTORY_DIR,
    DEFAULT_PROBE,
    ROOT,
    path_for_operator_message,
)
from conlanger.scripts.validation_cli import (
    asca_version,
    fork_asca_command,
    validation_asca_command,
)
from conlanger.validate.index_inventory import (
    FIELD_ISOLATION_ERROR_CSV_NAME,
    FIELD_ISOLATION_SKIPPED_CSV_NAME,
    FIELD_ISOLATION_SUCCESS_CSV_NAME,
    INVENTORY_CHANGELOG_CSV_NAME,
    INVENTORY_ERROR_CSV_NAME,
    INVENTORY_SKIPPED_CSV_NAME,
    INVENTORY_SUCCESS_CSV_NAME,
    UNSPECIFIED_SEGMENT_SKIP_REASON,
    ValidatedIndexRule,
    field_isolation_rows_for_validation_rows,
    field_isolation_rows_to_dataframe,
    filter_field_isolation_error,
    filter_field_isolation_skipped,
    filter_field_isolation_success,
    filter_inventory_by_ok,
    filter_inventory_skipped,
    iter_validated_compiled_rules,
    load_inventory_csv,
    matched_correction_rule_ids,
    ok_flip_changelog_rows,
    summarize_inventory,
    trim_compiled_rules_for_row_limit,
    validation_rows_to_dataframe,
    write_field_isolation_csvs,
    write_filtered_inventory_csvs,
    write_ok_flip_changelog,
)
from conlanger.validate.inventory_error_clusters import write_error_cluster_csvs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compiled-in", type=Path, default=DEFAULT_COMPILED_YAML)
    ap.add_argument(
        "--inventory-dir",
        type=Path,
        default=DEFAULT_INVENTORY_DIR,
        help=(
            "writes rule-inventory-success.csv / -error.csv / -skipped.csv, "
            "field-isolation-success.csv / -error.csv / -skipped.csv "
            "(when --field-isolation), "
            "rule-inventory-changelog.csv, "
            "error cluster CSVs, "
            "and rule-inventory-summary.md"
        ),
    )
    ap.add_argument(
        "--field-isolation",
        action=argparse.BooleanOptionalAction,
        default=False,
        help=("run field-isolation (default: False)"),
    )
    ap.add_argument("--probe-words", type=Path, default=DEFAULT_PROBE)
    ap.add_argument(
        "--use-asca-fork",
        action=argparse.BooleanOptionalAction,
        default=True,
        help=(
            "use the repo-local asca fork at lib/bin/asca for validation "
            "(default: on; off uses ASCA_BIN or PATH)"
        ),
    )
    ap.add_argument("--limit", type=int, default=0, help="optional cap for smoke tests")
    ap.add_argument(
        "--reset-changelog",
        action="store_true",
        help=(
            "overwrite rule-inventory-changelog.csv instead of appending "
            "(use after a column-schema change)"
        ),
    )
    args = ap.parse_args()

    if not args.compiled_in.is_file():
        print(
            f"ERROR: compiled rules YAML not found at {args.compiled_in}",
            file=sys.stderr,
        )
        return 1

    if not args.probe_words.is_file():
        print(f"ERROR: probe wordlist not found at {args.probe_words}", file=sys.stderr)
        return 1

    asca_command = validation_asca_command(
        use_fork=args.use_asca_fork,
        repo_root=ROOT,
    )
    if args.use_asca_fork and asca_command is None:
        fork = fork_asca_command(repo_root=ROOT)
        print(
            f"ERROR: asca fork not found at {fork} "
            "(install with cargo per docs/DEV.md, or pass --no-use-asca-fork)",
            file=sys.stderr,
        )
        return 1

    if asca_command is None:
        print(
            "ERROR: asca binary not found "
            "(install the fork per docs/DEV.md or use --use-asca-fork)",
            file=sys.stderr,
        )
        return 1

    if not asca_supports_validate(asca_bin=asca_command):
        print(
            "ERROR: asca binary lacks the validate subcommand "
            "(install the fork from docs/DEV.md, or use --no-use-asca-fork)",
            file=sys.stderr,
        )
        return 1

    compiled_doc = read_compiled_rules_yaml(args.compiled_in)
    corrections = load_index_corrections()
    unspecified_skip_rule_ids = frozenset(
        rule.id
        for rule in load_parser_config().skip_rules
        if rule.reason == UNSPECIFIED_SEGMENT_SKIP_REASON
    )
    bundles: list[ValidatedIndexRule] = iter_validated_compiled_rules(
        compiled_doc,
        probe_words=args.probe_words,
        asca_bin=asca_command,
    )
    rows = [row for bundle in bundles for row in bundle.validation_rows]
    field_rows: list = []
    if args.field_isolation:
        for bundle in bundles:
            field_rows.extend(
                field_isolation_rows_for_validation_rows(
                    bundle.validation_rows,
                    bundle.compile_targets,
                    asca_bin=asca_command,
                )
            )
    if args.limit:
        rows = rows[: args.limit]
        field_rows = field_rows[: args.limit]
        bundles = trim_compiled_rules_for_row_limit(bundles, rows)

    success_path = args.inventory_dir / INVENTORY_SUCCESS_CSV_NAME
    error_path = args.inventory_dir / INVENTORY_ERROR_CSV_NAME
    skipped_path = args.inventory_dir / INVENTORY_SKIPPED_CSV_NAME
    changelog_path = args.inventory_dir / INVENTORY_CHANGELOG_CSV_NAME
    summary_path = args.inventory_dir / "rule-inventory-summary.md"
    error_cluster_dir = args.inventory_dir / "error_clusters"
    field_isolation_dir = args.inventory_dir / "field_isolation"
    field_success_path = field_isolation_dir / FIELD_ISOLATION_SUCCESS_CSV_NAME
    field_error_path = field_isolation_dir / FIELD_ISOLATION_ERROR_CSV_NAME
    field_skipped_path = field_isolation_dir / FIELD_ISOLATION_SKIPPED_CSV_NAME

    previous = load_inventory_csv(args.inventory_dir)
    current_df = validation_rows_to_dataframe(rows)
    run_timestamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    flips = ok_flip_changelog_rows(previous, current_df, timestamp=run_timestamp)

    write_filtered_inventory_csvs(current_df, args.inventory_dir)
    error_df = filter_inventory_by_ok(current_df, ok=False)
    write_error_cluster_csvs(error_df, error_cluster_dir)
    if args.field_isolation:
        write_field_isolation_csvs(field_rows, field_isolation_dir)
    flip_n = write_ok_flip_changelog(
        flips,
        changelog_path,
        reset=args.reset_changelog,
    )
    changelog_action = "reset" if args.reset_changelog else "appended"

    correction_rule_ids = matched_correction_rule_ids(rows, corrections)
    summary = summarize_inventory(
        rows,
        source_yaml=path_for_operator_message(args.compiled_in),
        probe_words=path_for_operator_message(args.probe_words),
        asca_version=asca_version(asca_command),
        field_isolation_rows=field_rows,
        correction_rule_ids=correction_rule_ids,
        unspecified_skip_rule_ids=unspecified_skip_rule_ids,
    )
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(summary, encoding="utf-8")

    ok_n = len(filter_inventory_by_ok(current_df, ok=True))
    fail_n = len(filter_inventory_by_ok(current_df, ok=False))
    skipped_n = len(filter_inventory_skipped(current_df))
    lines = [
        f"wrote {path_for_operator_message(success_path)} rows={ok_n}",
        f"wrote {path_for_operator_message(error_path)} rows={fail_n}",
        f"wrote {path_for_operator_message(skipped_path)} rows={skipped_n}",
    ]
    if args.field_isolation:
        field_df = field_isolation_rows_to_dataframe(field_rows)
        field_ok_n = len(filter_field_isolation_success(field_df))
        field_fail_n = len(filter_field_isolation_error(field_df))
        field_skipped_n = len(filter_field_isolation_skipped(field_df))
        lines.extend(
            [
                f"wrote {path_for_operator_message(field_success_path)} rows={field_ok_n}",
                f"wrote {path_for_operator_message(field_error_path)} rows={field_fail_n}",
                f"wrote {path_for_operator_message(field_skipped_path)} rows={field_skipped_n}",
            ]
        )
    lines.extend(
        [
            (
                f"{changelog_action} {path_for_operator_message(changelog_path)} flips={flip_n} "
                f"timestamp={run_timestamp}"
            ),
            f"wrote {path_for_operator_message(summary_path)}",
        ]
    )
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Compile structured index YAML to ``asca_rules.yml`` via legacy-string render."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from conlanger.scripts.config_loaders import (
    apply_compiler_config_cli_overrides,
    load_compiler_config,
)
from conlanger.scripts.pipeline_defaults import path_for_operator_message
from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.io import load_structured_index
from conlanger.structured.paths import (
    DEFAULT_STRUCTURED_COMPILED_YAML,
    DEFAULT_STRUCTURED_YAML,
)
from conlanger.structured.render.legacy_strings import (
    structured_index_to_legacy_document,
)
from conlanger.tools.compiled_rules_yaml import (
    COMPILED_RULES_YAML_NAME,
    build_asca_rules_document,
    write_compiled_rules_yaml,
)
from conlanger.tools.index_inventory import iter_compiled_index_rules


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--yaml-in", type=Path, default=DEFAULT_STRUCTURED_YAML)
    ap.add_argument(
        "--compiled-out",
        type=Path,
        default=DEFAULT_STRUCTURED_COMPILED_YAML,
        help=f"writes {COMPILED_RULES_YAML_NAME} (default: diagnostics/structured/compile/)",
    )
    ap.add_argument("--limit", type=int, default=0, help="optional cap for smoke tests")
    ap.add_argument(
        "--compiler-config",
        type=Path,
        default=None,
        help=(
            "compiler YAML package "
            "(default: config/compile/asca/compiler_config.yml, validate profile)"
        ),
    )
    ap.add_argument(
        "--sample-sporadic",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    ap.add_argument(
        "--sample-dialect",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    ap.add_argument(
        "--sample-alternatives",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    if not args.yaml_in.is_file():
        print(f"ERROR: structured YAML not found at {args.yaml_in}", file=sys.stderr)
        return 1

    structured = load_structured_index(args.yaml_in.read_text(encoding="utf-8"))
    feature_mappings = load_parser_config().feature_mappings
    legacy_doc = structured_index_to_legacy_document(
        structured, feature_mappings=feature_mappings
    )

    compiler_config = apply_compiler_config_cli_overrides(
        load_compiler_config(args.compiler_config),
        sample_sporadic=args.sample_sporadic,
        sample_dialect=args.sample_dialect,
        sample_alternatives=args.sample_alternatives,
        seed=args.seed,
    )
    bundles = iter_compiled_index_rules(legacy_doc, compiler_config=compiler_config)
    if args.limit:
        bundles = bundles[: args.limit]

    document = build_asca_rules_document(bundles, compiler_config=compiler_config)
    write_compiled_rules_yaml(document, args.compiled_out)

    rule_count = sum(
        len(section.get("rules") or []) for section in document.get("sections") or []
    )
    print(
        f"wrote {path_for_operator_message(args.compiled_out)} "
        f"sections={len(document.get('sections') or [])} rules={rule_count}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

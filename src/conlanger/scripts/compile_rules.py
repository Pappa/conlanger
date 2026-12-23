"""Compile the typed rule index YAML to ``asca_rules.yml`` (compile stage only).

Typed rules are rendered to Index-shaped strings, then compiled (ADR-0019).
"""

import argparse
import sys
from pathlib import Path

from conlanger.compile.compiled_index_rules import iter_compiled_index_rules
from conlanger.compile.compiled_rules_yaml import (
    COMPILED_RULES_YAML_NAME,
    build_asca_rules_document,
    write_compiled_rules_yaml,
)
from conlanger.parse.config.loaders import load_parser_config
from conlanger.parse.io import load_index_document
from conlanger.parse.render import render_index_document
from conlanger.scripts.config_loaders import compiler_config_for_compile
from conlanger.scripts.pipeline_defaults import (
    DEFAULT_COMPILED_YAML,
    DEFAULT_COMPILER_CONFIG,
    DEFAULT_YAML,
    path_for_operator_message,
)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--yaml-in", type=Path, default=DEFAULT_YAML)
    ap.add_argument(
        "--compiled-out",
        type=Path,
        default=DEFAULT_COMPILED_YAML,
        help=f"writes {COMPILED_RULES_YAML_NAME} (default: diagnostics/compile/)",
    )
    ap.add_argument("--limit", type=int, default=0, help="optional cap for smoke tests")
    ap.add_argument(
        "--compiler-config",
        type=Path,
        default=DEFAULT_COMPILER_CONFIG,
        help=f"compiler YAML package (default: {path_for_operator_message(DEFAULT_COMPILER_CONFIG)})",
    )
    ap.add_argument(
        "--sample-sporadic",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="override sample_sporadic from compiler config (default: use YAML)",
    )
    ap.add_argument(
        "--sample-dialect",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="override sample_dialect from compiler config (default: use YAML)",
    )
    ap.add_argument(
        "--sample-alternatives",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="override sample_alternatives (single path vs validate fan-out)",
    )
    ap.add_argument(
        "--seed",
        type=int,
        default=None,
        help="override compile RNG seed from compiler config",
    )
    args = ap.parse_args()

    if not args.yaml_in.is_file():
        print(f"ERROR: parsed YAML not found at {args.yaml_in}", file=sys.stderr)
        return 1

    index = load_index_document(args.yaml_in.read_text(encoding="utf-8"))
    doc = render_index_document(
        index, feature_mappings=load_parser_config().feature_mappings
    )
    compiler_config = compiler_config_for_compile(
        args.compiler_config,
        sample_sporadic=args.sample_sporadic,
        sample_dialect=args.sample_dialect,
        sample_alternatives=args.sample_alternatives,
        seed=args.seed,
    )
    bundles = iter_compiled_index_rules(doc, compiler_config=compiler_config)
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

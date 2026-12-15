from conlanger.structured.config.loaders import load_parser_config
from conlanger.structured.parse.html_source import parse_html_tree
from conlanger.structured.parse.identity import (
    collect_legacy_identities,
    collect_structured_identities,
    compare_rule_identities,
)
from conlanger.structured.paths import DEFAULT_HTML, DEFAULT_LEGACY_YAML
from conlanger.tools.index_io import read_cleaned_index
from conlanger.utils.parsing import load_html_document


def test_structured_html_parse_matches_legacy_identity_fields():
    config = load_parser_config()
    html_root = load_html_document(DEFAULT_HTML)
    result = parse_html_tree(html_root, config, source_file=DEFAULT_HTML.name)
    legacy = read_cleaned_index(DEFAULT_LEGACY_YAML)
    mismatches = compare_rule_identities(
        collect_legacy_identities(legacy),
        collect_structured_identities(result.document),
    )
    assert mismatches == []
    assert len(collect_legacy_identities(legacy)) == 9201

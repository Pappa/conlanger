from conlanger.structured.config.models import ParserConfig
from conlanger.structured.parse.section_policy import (
    resolve_catch_all_else_rules,
    skipped_rule_status,
    skipped_section_status,
)


def test_skipped_section_status_reads_config():
    config = ParserConfig(skip_sections=[{"id": "1.2", "reason": "note"}])
    assert skipped_section_status("1.2", config) == "skipped"
    assert skipped_section_status("1.3", config) is None


def test_skipped_rule_status_sets_comment_from_reason():
    config = ParserConfig(skip_rules=[{"id": "r1", "reason": "prose only"}])
    status, comment = skipped_rule_status("r1", config)
    assert status == "skipped"
    assert comment == "prose only"


def test_skipped_rule_status_absent_id():
    config = ParserConfig(skip_rules=[{"id": "r1", "reason": "prose only"}])
    assert skipped_rule_status(None, config) == (None, None)


def test_skipped_section_status_empty_index():
    config = ParserConfig(skip_sections=[{"id": "1", "reason": ""}])
    assert skipped_section_status("", config) is None


def test_resolve_catch_all_else_rules_passthrough():
    rules = ["a", "b"]
    assert resolve_catch_all_else_rules(rules) == rules

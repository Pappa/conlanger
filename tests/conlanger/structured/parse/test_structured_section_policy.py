from conlanger.structured.config.models import ParserConfig
from conlanger.structured.models.contexts import Context
from conlanger.structured.models.rule import StructuredRule
from conlanger.structured.models.segments import LiteralSegment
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


def test_resolve_catch_all_else_rules_leaves_plain_rules() -> None:
    rules = [
        StructuredRule(rule_id="a", source="s", raw="a → b"),
        StructuredRule(rule_id="b", source="s", raw="c → d"),
    ]
    assert resolve_catch_all_else_rules(rules) == rules


def test_resolve_catch_all_else_rules_empty() -> None:
    assert resolve_catch_all_else_rules([]) == []


def test_multi_pattern_else_is_not_catch_all() -> None:
    rule = StructuredRule(
        rule_id="e",
        source="s",
        raw="t → k / else",
        env=Context(
            patterns=[[LiteralSegment(value="else")], [LiteralSegment(value="x")]]
        ),
    )
    resolved = resolve_catch_all_else_rules([rule])
    assert resolved[0].env == rule.env

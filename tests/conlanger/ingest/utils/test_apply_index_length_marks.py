"""Integration: ``apply_index_length_marks`` on ``IndexRule`` fields."""

from conlanger.ingest.models.index_models import IndexRule
from conlanger.ingest.utils.corpus_apply import apply_index_length_marks


def test_apply_index_length_marks_on_stages_and_env():
    rule = IndexRule(
        source="test",
        raw="a(ː) → e(ː) / _%oː",
        stages=["a(ː)", "e(ː)"],
        env={"context": "_$%oː"},
    )
    rule = apply_index_length_marks(rule)
    assert rule.stages == ["a(+long)", "e(+long)"]
    assert rule.env is not None
    assert rule.env.context == "_$%o[+long]"

"""Tests for the shared compile-test ASCA check."""

import pytest

from conlanger.compile.models.rules import DiachronicSeries
from tests.conlanger.compile.tools.asca.asca_checks import assert_series_valid_for_asca


@pytest.mark.parametrize(
    "rules",
    [
        [],
        [{"stages": ["a", "b"], "status": "skipped", "raw": "a → b"}],
    ],
)
def test_assert_series_valid_for_asca_fails_without_active_rule(rules):
    series = DiachronicSeries(
        {"index": "1", "section": "sec", "rules": rules}, format="asca"
    )
    with pytest.raises(AssertionError, match="no active rule"):
        assert_series_valid_for_asca(series)

"""Shared ASCA check for compile tests."""

from conlanger.appliers.asca import validate_asca_body
from conlanger.compile.models.rules import DiachronicSeries


def assert_series_valid_for_asca(series: DiachronicSeries) -> None:
    """Render *series* and validate it, requiring at least one active rule.

    ASCA accepts a file of comments only, so that case must fail here.
    """
    body = str(series)
    has_active_rule = any(
        line.startswith("\t") and not line.lstrip().startswith("#")
        for line in body.splitlines()
    )
    assert has_active_rule, f"series has no active rule:\n{body}"
    validate_asca_body(body)

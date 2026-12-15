"""Inventory parity summary helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from conlanger.structured.parity.inventory import (
    InventoryParitySummary,
    InventorySplitSummary,
    format_inventory_parity_summary,
    summarize_inventory_parity,
)
from conlanger.tools.index_inventory import (
    INVENTORY_SUCCESS_CSV_NAME,
)


def test_summarize_inventory_parity_reports_match_rate(tmp_path: Path) -> None:
    legacy_dir = tmp_path / "legacy"
    structured_dir = tmp_path / "structured"
    legacy_dir.mkdir()
    structured_dir.mkdir()
    frame = pd.DataFrame(
        [
            {
                "section_index": "1",
                "section_name": "S",
                "rule_id": "r1",
                "alt_idx": "",
                "step_idx": "",
                "source": "x",
                "ok": "OK",
                "rule": "a > b",
            }
        ]
    )
    frame.to_csv(legacy_dir / INVENTORY_SUCCESS_CSV_NAME, index=False)
    frame.to_csv(structured_dir / INVENTORY_SUCCESS_CSV_NAME, index=False)

    summary = summarize_inventory_parity(legacy_dir, structured_dir)
    success = summary.splits[0]
    assert success.split == INVENTORY_SUCCESS_CSV_NAME
    assert success.matched_keys == 1
    assert success.match_rate == 100.0


def test_format_inventory_parity_summary_includes_split_names() -> None:
    summary = InventoryParitySummary(
        splits=(
            InventorySplitSummary(
                split=INVENTORY_SUCCESS_CSV_NAME,
                legacy_rows=2,
                structured_rows=2,
                matched_keys=2,
                match_rate=100.0,
            ),
        )
    )
    text = format_inventory_parity_summary(summary)
    assert "inventory_parity_summary" in text
    assert INVENTORY_SUCCESS_CSV_NAME in text

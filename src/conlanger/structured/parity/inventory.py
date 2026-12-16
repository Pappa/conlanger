"""Compare rule-inventory CSV splits between legacy and structured runs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from conlanger.tools.index_inventory import (
    INVENTORY_ERROR_CSV_NAME,
    INVENTORY_SKIPPED_CSV_NAME,
    INVENTORY_SUCCESS_CSV_NAME,
)

_INVENTORY_SPLITS = (
    INVENTORY_SUCCESS_CSV_NAME,
    INVENTORY_ERROR_CSV_NAME,
    INVENTORY_SKIPPED_CSV_NAME,
)


@dataclass(frozen=True)
class InventorySplitSummary:
    split: str
    legacy_rows: int
    structured_rows: int
    matched_keys: int
    match_rate: float
    unmatched_rule_ids: frozenset[str] = frozenset()


@dataclass(frozen=True)
class InventoryParitySummary:
    splits: tuple[InventorySplitSummary, ...]


def _inventory_keys(df: pd.DataFrame) -> set[tuple[str, str, str, str]]:
    if df.empty:
        return set()
    keys: set[tuple[str, str, str, str]] = set()
    for row in df.itertuples(index=False):
        keys.add(
            (
                str(getattr(row, "rule_id", "")),
                str(getattr(row, "alt_idx", "") or ""),
                str(getattr(row, "step_idx", "") or ""),
                str(getattr(row, "ok", "")),
            )
        )
    return keys


def summarize_inventory_parity(
    legacy_dir: Path,
    structured_dir: Path,
) -> InventoryParitySummary:
    """Compare per-split inventory row keys between two inventory directories."""
    summaries: list[InventorySplitSummary] = []
    for split_name in _INVENTORY_SPLITS:
        legacy_path = legacy_dir / split_name
        structured_path = structured_dir / split_name
        legacy_df = (
            pd.read_csv(legacy_path) if legacy_path.is_file() else pd.DataFrame()
        )
        structured_df = (
            pd.read_csv(structured_path)
            if structured_path.is_file()
            else pd.DataFrame()
        )
        legacy_keys = _inventory_keys(legacy_df)
        structured_keys = _inventory_keys(structured_df)
        union = legacy_keys | structured_keys
        matched = legacy_keys & structured_keys
        unmatched = union - matched
        rate = (100.0 * len(matched) / len(union)) if union else 100.0
        summaries.append(
            InventorySplitSummary(
                split=split_name,
                legacy_rows=len(legacy_df),
                structured_rows=len(structured_df),
                matched_keys=len(matched),
                match_rate=rate,
                unmatched_rule_ids=frozenset(key[0] for key in unmatched),
            )
        )
    return InventoryParitySummary(splits=tuple(summaries))


def format_inventory_parity_summary(summary: InventoryParitySummary) -> str:
    lines = ["inventory_parity_summary:"]
    for row in summary.splits:
        lines.append(
            f"  {row.split} legacy_rows={row.legacy_rows} "
            f"structured_rows={row.structured_rows} "
            f"matched_keys={row.matched_keys} match_rate={row.match_rate:.2f}%"
        )
    return "\n".join(lines)

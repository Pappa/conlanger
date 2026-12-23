"""Compile every Index rule to its ASCA targets."""

from __future__ import annotations

from typing import Any

from conlanger.compile.inventory_targets import (
    InventoryTarget,
    resolve_inventory_targets,
)
from conlanger.compile.models.config import CompilerConfig
from conlanger.utils.models import FrozenStrictModel


class CompiledIndexRule(FrozenStrictModel):
    """Per index rule: compile targets (ticket 159)."""

    section: dict[str, Any]
    rule: dict[str, Any]
    rule_id: str
    compile_targets: list[InventoryTarget]


def compile_index_rule(
    section: dict[str, Any],
    rule: dict[str, Any],
    rule_id: str,
    *,
    compiler_config: CompilerConfig | None = None,
) -> CompiledIndexRule:
    """Compile one index rule to inventory targets (no ASCA validation)."""
    if rule.get("status") == "skipped":
        return CompiledIndexRule(
            section=section,
            rule=rule,
            rule_id=rule_id,
            compile_targets=[InventoryTarget()],
        )

    targets = resolve_inventory_targets(
        section, rule, rule_id, compiler_config=compiler_config
    )
    return CompiledIndexRule(
        section=section,
        rule=rule,
        rule_id=rule_id,
        compile_targets=targets,
    )


def iter_compiled_index_rules(
    doc: dict[str, Any],
    *,
    compiler_config: CompilerConfig | None = None,
) -> list[CompiledIndexRule]:
    """Compile every index rule and return bundles without ASCA validation."""
    bundles: list[CompiledIndexRule] = []
    for section in doc.get("sections") or []:
        if section.get("status") == "skipped":
            continue
        for rule in section.get("rules") or []:
            rule_id = str(rule.get("rule_id", ""))
            bundles.append(
                compile_index_rule(
                    section,
                    rule,
                    rule_id,
                    compiler_config=compiler_config,
                )
            )
    return bundles

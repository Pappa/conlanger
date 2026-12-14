Type: task
Status: ready
Plan: [0003-plan-cleaned-rule-index.md](0003-plan-cleaned-rule-index.md)
Overview: Tier-3 prose, position, dialect, else, sporadic, and gloss handling (parse + render).
Blocked by: 0068

## Problem Statement

~16% of rules carry prose-derived `position`, `dialect`, `comment`, `sporadic`, and conditional language ([0058](../spikes/0058-structured-rules-migration.md)); these drive most parity risk if dropped into comments silently.

## Description

Add `structured/parse/prose.py` and extend `Context` population: `position` relations (`medial`, `in`, `near`, `adjacent_to`, `penult`), `dialect`, catch-all `/ else` → complementary exception (legacy F1 parity), gloss/uncertainty strip, `sporadic` flag. Render to legacy string or mapping shapes expected by `materialize_index_rule_env_exception`. Log any fallback that clears `env` to `comment` in parse diagnostics (counts against quality, not silent pass).

## Acceptance Criteria

1. Goldens for prose-heavy samples cited in 0058 (e.g. `Blin-t`, `Egyptian-Arabic-V` env, `else` rules).
2. No regression on Tier-1/2 goldens; full corpus `create_structured_index` completes with diagnostics file listing unparsed or fallback rules.
3. `compare_structured_parity` documents Tier-3 inventory delta vs legacy.
4. `uv run check` passes.
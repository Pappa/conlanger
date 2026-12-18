"""Tests for ``sample_asca_guess_fixtures`` (structured source of truth)."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pytest

from conlanger.appliers.asca import ASCAValidationError, validate_asca
from conlanger.scripts import sample_asca_guess_fixtures as mod
from tests.conftest import ASCA_VALIDATE_INSTALLED
from tests.conlanger.structured_fixture_paths import RENDER_GOLDEN_SLICE_STRUCTURED_YAML


def test_collect_schg_rules_reads_structured_yaml_as_legacy_rule_dicts() -> None:
    rules = mod.collect_schg_rules(RENDER_GOLDEN_SLICE_STRUCTURED_YAML)

    by_id = {rule["rule_id"]: rule for rule in rules}
    assert len(rules) == 11
    assert by_id["Proto-Omotic-t"]["stages"] == ["t", "∅"]
    assert by_id["Proto-Omotic-t"]["env"] == "_s#"
    assert by_id["Proto-Omotic-t"]["source"] == "index_diachronica.html:958"


def _run_main(monkeypatch, *args: str) -> int:
    monkeypatch.setattr(sys, "argv", ["sample_asca_guess_fixtures", *args])
    return mod.main()


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _fake_validate(rule) -> bool:
    if "index_diachronica.html_958" not in str(rule):
        raise ASCAValidationError("rejected")
    return True


def test_main_appends_guess_rows_from_structured_yaml(
    tmp_path: Path, monkeypatch
) -> None:
    csv_path = tmp_path / "rules.csv"
    csv_path.write_text(
        ",".join(mod.FIELDNAMES[:8]) + "\nabc,x.html:1,a → b,a,b,,,False\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(mod, "validate_asca", _fake_validate)

    code = _run_main(
        monkeypatch,
        "--yaml-in",
        str(RENDER_GOLDEN_SLICE_STRUCTURED_YAML),
        "--csv",
        str(csv_path),
        "-n",
        "11",
    )

    assert code == 0
    rows = _read_rows(csv_path)
    assert rows[0]["kind"] == "html_extract"
    guesses = [row for row in rows if row["kind"] == "asca_guess"]
    assert len(guesses) == 11
    omotic_t = next(row for row in guesses if row["raw"] == "t → ∅ / _s#")
    assert omotic_t["input"] == "t"
    assert omotic_t["output"] == "∅"
    assert omotic_t["asca_env"] == "_s#"
    assert omotic_t["asca_expect_ok"] == "True"
    assert omotic_t["id"] == mod.fixture_id("index_diachronica.html:958")
    note = csv_path.with_suffix(".asca_guess_seed.txt").read_text(encoding="utf-8")
    assert "yaml=render_golden_slice_structured.yml" in note
    assert "asca_guess_total=11" in note
    assert "asca_guess_ok=1\n" in note


def test_main_refuses_existing_guesses_unless_replaced(
    tmp_path: Path, monkeypatch
) -> None:
    csv_path = tmp_path / "rules.csv"
    monkeypatch.setattr(mod, "validate_asca", _fake_validate)
    base = ["--yaml-in", str(RENDER_GOLDEN_SLICE_STRUCTURED_YAML)]
    base += ["--csv", str(csv_path), "-n", "3"]

    assert _run_main(monkeypatch, *base) == 0
    assert _run_main(monkeypatch, *base) == 1
    assert _run_main(monkeypatch, *base, "--replace-guesses") == 0
    assert len(_read_rows(csv_path)) == 3


def test_main_fails_when_sample_exceeds_rule_count(tmp_path: Path, monkeypatch) -> None:
    code = _run_main(
        monkeypatch,
        "--yaml-in",
        str(RENDER_GOLDEN_SLICE_STRUCTURED_YAML),
        "--csv",
        str(tmp_path / "rules.csv"),
        "-n",
        "12",
    )

    assert code == 1


def test_guess_asca_fields_for_skipped_rule_is_empty() -> None:
    guess = mod.guess_asca_fields({"status": "skipped", "stages": ["a", "b"]})

    assert set(guess.values()) == {""}


def test_guess_asca_fields_pairs_parallel_segments_and_anchors_env() -> None:
    guess = mod.guess_asca_fields(
        {"stages": ["p t", "b d"], "env": "V (sometimes)", "exception": "#"}
    )

    assert guess == {
        "asca_input": "p, t",
        "asca_output": "b, d",
        "asca_env": "V_",
        "asca_exception": "#",
    }


def test_guess_asca_fields_defaults_missing_output_to_null() -> None:
    guess = mod.guess_asca_fields({"stages": ["h"], "env": "_#"})

    assert guess["asca_input"] == "h"
    assert guess["asca_output"] == "∅"
    assert guess["asca_env"] == "_#"


def test_guess_asca_fields_appends_focus_before_trailing_boundary() -> None:
    guess = mod.guess_asca_fields({"stages": ["a", "0"], "env": "V#"})

    assert guess["asca_output"] == "∅"
    assert guess["asca_env"] == "_V#"


def test_guess_field_normalises_length_features_and_set_diacritics() -> None:
    assert mod.guess_field("aː") == "a:[+long]"
    assert mod.guess_field("{d,n}ʲ") == "{dʲ,nʲ}"
    assert mod.guess_field("C[+ voiced]") == "C[+voice]"
    assert mod.guess_field("(h)a") == "ha"
    assert mod.guess_field("(h)_", is_env=True) == "(h)_"
    assert mod.guess_field("— t₂ when stressed") == "t2"
    assert mod.guess_field(None) == ""


def test_build_sound_change_rule_skips_empty_input() -> None:
    guess = {"asca_input": "", "asca_output": "b"}

    assert mod.build_sound_change_rule(guess, source="x.html:1") is None


def test_guess_asca_fields_uses_only_context_string_of_mapping_contexts() -> None:
    guess = mod.guess_asca_fields(
        {
            "stages": ["e", "i"],
            "env": {"context": "O_", "position": {"in": "#U"}},
            "exception": {"dialect": True},
        }
    )

    assert guess["asca_env"] == "O_"
    assert guess["asca_exception"] == ""


def test_build_sound_change_rule_renders_guess_fields_verbatim() -> None:
    guess = {
        "asca_input": "t",
        "asca_output": "d",
        "asca_env": "V_V",
        "asca_exception": "#_",
    }

    series = mod.build_sound_change_rule(guess, source="x.html:1")

    assert str(series) == "@ fixture - x.html_1\n\tt > d / V_V // #_\n"


_POSITION_ENV_YAML = """\
name: Index Diachronica
sections:
- section: Proto-Algonquian to Blackfoot
  index: '9.1'
  rules:
  - rule_id: Blackfoot-e_2
    source: index_diachronica.html:1758
    raw: 'e → ∅ / O_ in #U (not universal)'
    stages:
    - e
    - null
    env:
      patterns:
      - - kind: class
          value: O
        - _
      position:
        in:
        - - '#'
          - kind: class
            value: U
"""


def test_main_keeps_position_conditions_in_descriptive_env_column(
    tmp_path: Path, monkeypatch
) -> None:
    yaml_path = tmp_path / "structured.yml"
    yaml_path.write_text(_POSITION_ENV_YAML, encoding="utf-8")
    csv_path = tmp_path / "rules.csv"
    monkeypatch.setattr(mod, "validate_asca", _fake_validate)

    code = _run_main(
        monkeypatch, "--yaml-in", str(yaml_path), "--csv", str(csv_path), "-n", "1"
    )

    assert code == 0
    (row,) = _read_rows(csv_path)
    assert json.loads(row["env"]) == {"context": "O_", "position": {"in": "#U"}}
    assert row["asca_env"] == "O_"


@pytest.mark.skipif(
    not ASCA_VALIDATE_INSTALLED,
    reason="asca validate subcommand not available",
)
def test_build_sound_change_rule_passes_real_asca_validation() -> None:
    guess = mod.guess_asca_fields({"stages": ["t", "d"], "env": "V_V"})

    series = mod.build_sound_change_rule(guess, source="x.html:1")

    assert validate_asca(series) is True

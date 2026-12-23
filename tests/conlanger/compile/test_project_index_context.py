"""``IndexContext`` YAML shape and its projection to compile env/exception strings."""

from __future__ import annotations

import pytest
import yaml

from conlanger.compile.project_index_context import (
    env_exception_input_to_string,
    resolve_index_context_to_string,
    resolve_rule_env_exception_for_compile,
)
from conlanger.utils.index_models import IndexContext
from conlanger.utils.transform_fields import MEDIAL_BOUNDARY_EXCEPTION


@pytest.mark.parametrize(
    "yaml_doc, expected",
    [
        pytest.param(
            """
env:
  context: "#_"
  position:
    adjacent_to: C
  dialect: northern
""",
            {
                "context": "#_",
                "position": {"adjacent_to": "C"},
                "dialect": "northern",
            },
            id="context_position_dialect_scalar",
        ),
        pytest.param(
            """
env:
  position:
    adjacent_to:
      - N
      - V
    medial: true
  dialect:
    - west
    - gascon
""",
            {
                "position": {"adjacent_to": ["N", "V"], "medial": True},
                "dialect": ["west", "gascon"],
            },
            id="position_lists_and_dialect_list",
        ),
        pytest.param(
            """
env:
  dialect: true
""",
            {
                "dialect": True,
            },
            id="dialect_bool",
        ),
    ],
)
def test_index_context_yaml_round_trip(yaml_doc, expected):
    loaded = yaml.safe_load(yaml_doc)
    ctx = IndexContext.model_validate(loaded["env"])
    assert ctx.model_dump(exclude_none=True) == expected
    round_trip = yaml.safe_load(
        yaml.safe_dump({"env": ctx.model_dump(exclude_none=True)})
    )
    assert round_trip["env"] == expected


@pytest.mark.parametrize(
    "input, expected",
    [
        pytest.param("_#", "_#", id="passthrough"),
        pytest.param(IndexContext(context="_#"), "_#", id="index_context"),
    ],
)
def test_env_exception_input_to_string(input, expected):
    assert env_exception_input_to_string(input) == expected


@pytest.mark.parametrize(
    "ctx, expected",
    [
        pytest.param(
            IndexContext(position={"adjacent_to": "C"}),
            "_,C",
            id="adjacent_to_single_char",
        ),
        pytest.param(
            IndexContext(position={"adjacent_to": ["C"]}),
            "_,C",
            id="adjacent_to_single_char_list",
        ),
        pytest.param(IndexContext(position={"medial": True}), "", id="medial"),
        pytest.param(
            IndexContext(context="#_", position={"adjacent_to": "C"}),
            "#_, _,C",
            id="merges_context_with_adjacent_to",
        ),
        pytest.param(
            IndexContext(context="V_C", position={"near": "u"}),
            "V_C, _,u",
            id="merges_context_with_near",
        ),
        pytest.param(
            IndexContext(
                context="C[-voice]_n",
                position={"medial": True},
            ),
            "C[-voice]_n",
            id="structural_context_with_medial_position",
        ),
        pytest.param(
            IndexContext(position={"adjacent_to": "CV"}),
            "_,CV",
            id="ignores_multi_char_adjacent_to",
        ),
        pytest.param(
            IndexContext(position={"near": "u"}),
            "_,u",
            id="near_u",
        ),
        pytest.param(
            IndexContext(position={"in": "%#"}),
            "<(..)_(..)>#",
            id="in_u_hash",
        ),
        pytest.param(
            IndexContext(position={"in": "#%"}),
            "#<(..)_(..)>",
            id="in_hash_u",
        ),
        pytest.param(
            IndexContext(position={"in": "U[-stress]"}),
            "<(..)_(..)>:[-stress]",
            id="in_u_minus_stress",
        ),
        pytest.param(
            IndexContext(position={"in": "U:[+stress]"}),
            "<(..)_(..)>:[+stress]",
            id="in_u_colon_stress_matrix",
        ),
        pytest.param(
            IndexContext(context="C_CV", position={"in": "U[-stress]"}),
            "C_CV in <(..)_(..)>:[-stress]",
            id="merges_context_with_in",
        ),
        pytest.param(
            IndexContext(position={"penult": True}),
            "%_",
            id="penult_position",
        ),
        pytest.param(
            IndexContext(context="V_C", position={"penult": True}),
            "V_C, %_",
            id="penult_with_structural_context",
        ),
    ],
)
def test_resolve_index_context(ctx, expected):
    assert resolve_index_context_to_string(ctx) == expected


def test_resolve_index_context_skips_relation_without_template():
    ctx = IndexContext(position={"in": "U#"})
    assert (
        resolve_index_context_to_string(ctx, {"adjacent_to": "{v}_", "near": "_{v}"})
        == ""
    )


@pytest.mark.parametrize(
    ("env", "exception", "expected_env", "expected_exc"),
    [
        (
            {"position": {"medial": True}},
            None,
            "_",
            MEDIAL_BOUNDARY_EXCEPTION,
        ),
        (
            {"context": "C[-voice]_n", "position": {"medial": True}},
            None,
            "C[-voice]_n",
            MEDIAL_BOUNDARY_EXCEPTION,
        ),
        (
            {"position": {"near": "u"}},
            None,
            "_,u",
            None,
        ),
        (
            {"position": {"in": "U[-stress]"}},
            None,
            "<(..)_(..)>:[-stress]",
            None,
        ),
        (
            {"position": {"medial": True}},
            {"context": "_ɡ"},
            None,
            "_ɡ, #_, _#",
        ),
    ],
)
def test_resolve_rule_env_exception_for_compile(
    env, exception, expected_env, expected_exc
):
    assert resolve_rule_env_exception_for_compile(env, exception) == (
        expected_env,
        expected_exc,
    )


def test_resolve_rule_env_exception_accepts_index_context_instances():
    env_ctx = IndexContext(context="V_C")
    exc_ctx = IndexContext(position={"penult": True})
    assert resolve_rule_env_exception_for_compile(env_ctx, exc_ctx) == (
        "V_C",
        "%_",
    )


def test_merge_medial_boundary_exception_is_idempotent():
    from conlanger.compile.project_index_context import merge_medial_boundary_exception

    assert merge_medial_boundary_exception(MEDIAL_BOUNDARY_EXCEPTION) == (
        MEDIAL_BOUNDARY_EXCEPTION
    )


def test_coerce_optional_index_context_rejects_invalid_type():
    from conlanger.compile.project_index_context import _coerce_optional_index_context

    with pytest.raises(TypeError, match="Invalid env/exception"):
        _coerce_optional_index_context(1)


def test_resolve_index_context_empty_adjacent_list():
    assert (
        resolve_index_context_to_string(IndexContext(position={"adjacent_to": []}))
        == ""
    )


def test_resolve_index_context_ignores_unknown_position_keys():
    assert resolve_index_context_to_string(IndexContext(position={"other": True})) == ""

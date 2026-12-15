import pytest
from pydantic import ValidationError

from conlanger.utils.models import FrozenStrictModel, StrictModel


class SampleStrict(StrictModel):
    value: int


class SampleFrozen(FrozenStrictModel):
    name: str


def test_strict_model_rejects_extra_fields():
    model = SampleStrict(value=1)
    assert model.value == 1

    with pytest.raises(ValidationError) as exc_info:
        SampleStrict(value=1, extra_key="nope")

    assert exc_info.value.errors()[0]["type"] == "extra_forbidden"


def test_frozen_strict_model_is_immutable():
    first = SampleFrozen(name="x")
    second = SampleFrozen(name="x")
    assert first == second
    assert hash(first) == hash(second)

    with pytest.raises(ValidationError) as exc_info:
        first.name = "y"

    assert exc_info.value.errors()[0]["type"] == "frozen_instance"

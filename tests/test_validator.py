"""Test cases for validate_jsonstat error formatting."""

import pytest
from pydantic import ValidationError

from jsonstat_validator.utils import JSONStatValidationError
from jsonstat_validator.validator import validate_jsonstat


def test_validation_errors_are_formatted_one_per_line() -> None:
    """Test that each pydantic error becomes one 'Error at' line, in order."""
    data = {
        "version": "2.0",
        "class": "dataset",
        "id": ["t"],
        "size": [2],
        "value": [1, {}],
        "dimension": {"t": {"category": {"index": ["a", "b"]}}},
        "foo": 1,
    }
    with pytest.raises(JSONStatValidationError) as exc_info:
        validate_jsonstat(data)

    value_loc = "dataset.value.list[nullable[union[float,int,str]]][1]"
    assert str(exc_info.value) == "\n".join(
        [
            "JSON-stat validation failed:",
            f"Error at '{value_loc}.float': Input should be a valid number (type=float_type)",
            f"Error at '{value_loc}.int': Input should be a valid integer (type=int_type)",
            f"Error at '{value_loc}.str': Input should be a valid string (type=string_type)",
            "Error at 'dataset.value.dict[str,nullable[union[float,int,str]]]': "
            "Input should be a valid dictionary (type=dict_type)",
            "Error at 'dataset.foo': Extra inputs are not permitted (type=extra_forbidden)",
        ]
    )
    assert isinstance(exc_info.value.__cause__, ValidationError)

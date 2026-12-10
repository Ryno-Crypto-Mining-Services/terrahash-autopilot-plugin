"""JSON values without treating tool output as instructions."""

from __future__ import annotations

from collections.abc import Mapping

from autopilot_client_core.errors import SchemaMismatchError

type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

RESULT_BYTES = 100_000
RESULT_DEPTH = 32


def _result_size(value: object, depth: int) -> int:
    """Measure a tool result. Stop at the first bound instead of copying it."""
    if depth > RESULT_DEPTH:
        raise SchemaMismatchError("tool result is too large")
    if value is None or isinstance(value, bool):
        size = 4
    elif isinstance(value, str):
        size = len(value)
    elif isinstance(value, int | float):
        size = len(str(value))
    elif isinstance(value, list):
        size = 2
        for item in value:
            size += _result_size(item, depth + 1)
            if size > RESULT_BYTES:
                raise SchemaMismatchError("tool result is too large")
        return size
    elif isinstance(value, dict):
        size = 2
        for key, item in value.items():
            if not isinstance(key, str):
                raise SchemaMismatchError("expected string keys")
            size += len(key) + _result_size(item, depth + 1)
            if size > RESULT_BYTES:
                raise SchemaMismatchError("tool result is too large")
        return size
    else:
        raise SchemaMismatchError("value is not JSON")
    if size > RESULT_BYTES:
        raise SchemaMismatchError("tool result is too large")
    return size


def copy_bounded_result(value: object) -> JsonValue:
    """Copy a tool result. Over the size or depth bound, raise instead of copying."""
    _result_size(value, 1)
    return json_value(value)


def json_value(value: object) -> JsonValue:
    """Copy a JSON-compatible object. Rejects anything else."""
    if value is None or isinstance(value, str | bool):
        return value
    if isinstance(value, int | float):
        return value
    if isinstance(value, list):
        return [json_value(item) for item in value]
    if isinstance(value, dict):
        return json_object(value)
    raise SchemaMismatchError("value is not JSON")


def json_object(value: object) -> dict[str, JsonValue]:
    """Copy a JSON object."""
    if not isinstance(value, dict):
        raise SchemaMismatchError("expected a JSON object")
    copied: dict[str, JsonValue] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise SchemaMismatchError("expected string keys")
        copied[key] = json_value(item)
    return copied


def mapping_object(value: Mapping[str, JsonValue]) -> dict[str, JsonValue]:
    """Copy a mapping into a plain object the schema checker can read."""
    return {key: json_value(item) for key, item in value.items()}

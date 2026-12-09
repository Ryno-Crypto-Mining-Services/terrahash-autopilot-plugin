"""Turn an untrusted tools/list into allowlisted read-only tools."""

from __future__ import annotations

import json

import mcp.types as types
from jsonschema import Draft7Validator, Draft202012Validator  # type: ignore[import-untyped]
from jsonschema.exceptions import SchemaError  # type: ignore[import-untyped]
from jsonschema.exceptions import ValidationError as JsonSchemaError

from autopilot_client_core.allowlist import PINNED_REQUIRED, allowlist_for, name_blocked
from autopilot_client_core.errors import SchemaMismatchError
from autopilot_client_core.jsonutil import JsonValue, json_object, mapping_object
from autopilot_client_core.models import Discovery, ExposedTool, RejectedTool
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION

_DESCRIPTION_LIMIT = 2000
_SCHEMA_LIMIT = 100_000


def _schema_json(tool: types.Tool) -> str | None:
    try:
        schema = json_object(tool.inputSchema)
    except SchemaMismatchError:
        return None
    encoded = json.dumps(schema, sort_keys=True, separators=(",", ":"))
    if len(encoded) > _SCHEMA_LIMIT:
        return None
    dialect = schema.get("$schema")
    try:
        if isinstance(dialect, str) and "2020-12" in dialect:
            Draft202012Validator.check_schema(schema)
        else:
            Draft7Validator.check_schema(schema)
    except SchemaError:
        return None
    return encoded


def _required(schema_json: str) -> frozenset[str] | None:
    schema = json.loads(schema_json)
    if not isinstance(schema, dict):
        return None
    raw = schema.get("required", [])
    if raw is None:
        return frozenset()
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        return None
    return frozenset(raw)


def _explicitly_read_only(tool: types.Tool) -> bool:
    annotations = tool.annotations
    if annotations is None:
        return False
    return annotations.readOnlyHint is True and annotations.destructiveHint is False


def _idempotent(tool: types.Tool) -> bool:
    annotations = tool.annotations
    return annotations is not None and annotations.idempotentHint is True


def classify_tools(server_id: str, tools: list[types.Tool]) -> Discovery:
    """Expose a tool only when it is allowlisted, read-only, and schema-pinned."""
    if server_id not in {"autopilot", "btc-insights"}:
        raise SchemaMismatchError("unknown server")
    allowlist = allowlist_for(server_id)
    exposed: list[ExposedTool] = []
    rejected: list[RejectedTool] = []
    for tool in tools:
        if name_blocked(tool.name) or tool.name not in allowlist or not _explicitly_read_only(tool):
            rejected.append(RejectedTool(name=tool.name, code="tool_not_allowed"))
            continue
        schema_json = _schema_json(tool)
        if schema_json is None:
            rejected.append(RejectedTool(name=tool.name, code="schema_mismatch"))
            continue
        pinned = PINNED_REQUIRED.get((server_id, tool.name))
        required = _required(schema_json)
        if pinned is not None and required != pinned:
            rejected.append(RejectedTool(name=tool.name, code="schema_mismatch"))
            continue
        description = tool.description or ""
        exposed.append(
            ExposedTool(
                server_id=server_id,
                name=tool.name,
                namespaced=f"{server_id}.{tool.name}",
                untrusted_description=description[:_DESCRIPTION_LIMIT],
                input_schema_json=schema_json,
                read_only=True,
                idempotent=_idempotent(tool),
            )
        )
    return Discovery(
        server_id=server_id,
        protocol=PINNED_PROTOCOL_VERSION,
        exposed=exposed,
        rejected=rejected,
    )


def validate_arguments(tool: ExposedTool, arguments: dict[str, JsonValue]) -> None:
    """Check arguments against the advertised schema. The error does not echo them."""
    schema = json.loads(tool.input_schema_json)
    if not isinstance(schema, dict):
        raise SchemaMismatchError("tool schema is not an object")
    dialect = schema.get("$schema")
    validator: Draft7Validator
    if isinstance(dialect, str) and "2020-12" in dialect:
        try:
            Draft202012Validator(schema).validate(mapping_object(arguments))
        except (JsonSchemaError, SchemaError):
            raise SchemaMismatchError("arguments do not match the tool schema") from None
        return
    try:
        validator = Draft7Validator(schema)
        validator.validate(mapping_object(arguments))
    except (JsonSchemaError, SchemaError):
        raise SchemaMismatchError("arguments do not match the tool schema") from None

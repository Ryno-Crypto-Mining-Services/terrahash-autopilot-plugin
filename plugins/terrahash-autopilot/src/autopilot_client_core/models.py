"""Public result shapes. Tool descriptions are stored as data."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from autopilot_client_core.jsonutil import JsonValue
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION


class ExposedTool(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: Literal["autopilot", "btc-insights"]
    name: str
    namespaced: str
    untrusted_description: str
    input_schema_json: str
    read_only: bool
    idempotent: bool


class RejectedTool(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    code: Literal["tool_not_allowed", "schema_mismatch"]


class Discovery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: Literal["autopilot", "btc-insights"]
    protocol: Literal["2025-06-18"] = PINNED_PROTOCOL_VERSION
    exposed: list[ExposedTool]
    rejected: list[RejectedTool]

    def exposed_named(self, name: str) -> ExposedTool | None:
        for tool in self.exposed:
            if tool.name == name:
                return tool
        return None

    def rejected_named(self, name: str) -> RejectedTool | None:
        for tool in self.rejected:
            if tool.name == name:
                return tool
        return None


class ProvenanceReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str
    timestamp: str
    units: str
    freshness: str
    assumptions: list[str]
    data_mode: Literal["fixture", "unspecified"]
    correlation_id: str


class CallResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ok: Literal[True] = True
    tool: str
    correlation_id: str
    provenance: ProvenanceReport
    data: JsonValue


class DoctorCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server_id: Literal["autopilot", "btc-insights"]
    ok: bool
    connectivity: Literal["ok", "failed"]
    auth: str
    protocol: str
    contract: Literal["ok", "failed"]
    detail: str


class DoctorReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ok: bool
    checks: list[DoctorCheck] = Field(default_factory=list)

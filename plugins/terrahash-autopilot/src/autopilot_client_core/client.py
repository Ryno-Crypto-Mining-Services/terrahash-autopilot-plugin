"""Discover the two MCP servers, list allowlisted tools, and call one of them."""

from __future__ import annotations

import asyncio
import json
import random
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import timedelta
from typing import Protocol

import mcp.types as types

from autopilot_client_core.allowlist import allowlist_for
from autopilot_client_core.auth import assert_token_fresh, build_headers
from autopilot_client_core.cache import DiscoveryCache
from autopilot_client_core.classify import classify_tools, validate_arguments
from autopilot_client_core.config import (
    ResolvedServer,
    Runtime,
    _usable_url,
    bearer_transport_allowed,
    loopback_url,
)
from autopilot_client_core.errors import (
    CallTimeoutError,
    ClientError,
    ConfigError,
    InvalidTokenError,
    ProtocolRevisionError,
    SchemaMismatchError,
    ToolNotAllowedError,
    UnknownToolError,
    UpstreamError,
    map_transport_error,
)
from autopilot_client_core.jsonutil import (
    RESULT_BYTES,
    JsonValue,
    copy_bounded_result,
    mapping_object,
)
from autopilot_client_core.models import (
    CallResult,
    Discovery,
    DoctorCheck,
    DoctorReport,
    ExposedTool,
)
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION
from autopilot_client_core.provenance import provenance_from
from autopilot_client_core.transport import ToolSession, list_all_tools, open_pinned

Sleeper = Callable[[float], Awaitable[None]]


class SessionOpener(Protocol):
    """Opens one MCP session. Tests replace this; the default is streamable HTTP."""

    def __call__(
        self,
        url: str,
        headers: Mapping[str, str],
        timeout: float,
    ) -> AbstractAsyncContextManager[ToolSession]: ...


def backoff_seconds(attempt: int, rng: random.Random) -> float:
    """Short jittered delay. `attempt` starts at 1."""
    sample = rng.random()
    if not isinstance(sample, float):
        return 0.05
    power = 1
    for _ in range(max(attempt - 1, 0)):
        power *= 2
    return 0.05 * power + sample * 0.05


def split_tool(namespaced: str) -> tuple[str, str]:
    server_id, separator, tool_name = namespaced.partition(".")
    if separator != "." or server_id not in {"autopilot", "btc-insights"}:
        raise UnknownToolError("tool is not advertised")
    if not tool_name or "." in tool_name:
        raise UnknownToolError("tool is not advertised")
    return server_id, tool_name


def _json_object(text: str) -> JsonValue | None:
    if len(text) > RESULT_BYTES:
        raise SchemaMismatchError("tool result is too large")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return None
    if isinstance(parsed, dict):
        return copy_bounded_result(parsed)
    return None


def _unwrap(value: JsonValue) -> JsonValue:
    """Read an AgentResult that the server returned as a JSON string.

    FastMCP wraps a string return as ``{"result": "<json>"}``. The Autopilot
    tools return that string, and the evidence lives inside it.
    """
    if isinstance(value, str):
        parsed = _json_object(value)
        return value if parsed is None else parsed
    if isinstance(value, dict):
        wrapped = value.get("result")
        if set(value) == {"result"} and isinstance(wrapped, str):
            parsed = _json_object(wrapped)
            if parsed is not None:
                return parsed
    return value


def _payload(result: types.CallToolResult) -> JsonValue:
    if result.isError:
        raise UpstreamError("tool returned an error")
    if result.structuredContent is not None:
        return _unwrap(copy_bounded_result(result.structuredContent))
    texts = [item.text for item in result.content if isinstance(item, types.TextContent)]
    if len(texts) != 1:
        raise SchemaMismatchError("tool result had no JSON object")
    parsed = _json_object(texts[0])
    if parsed is None:
        raise SchemaMismatchError("tool result was not JSON")
    return _unwrap(parsed)


class AutopilotClient:
    """One tenant's client. A shared cache still partitions entries by tenant id."""

    def __init__(
        self,
        runtime: Runtime,
        *,
        cache: DiscoveryCache | None = None,
        opener: SessionOpener | None = None,
        rng: random.Random | None = None,
        sleeper: Sleeper | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._runtime = runtime
        self._cache = cache or DiscoveryCache(runtime.cache_ttl_seconds)
        self._opener = opener or _default_opener
        self._rng = rng or random.Random()
        self._sleeper = sleeper or _async_sleep
        self._clock = clock or time.time

    def _server(self, server_id: str) -> ResolvedServer:
        for server in self._runtime.servers:
            if server.id == server_id:
                return server
        raise UnknownToolError("tool is not advertised")

    def _prepare(self, server: ResolvedServer) -> str:
        if server.problem or not server.url:
            raise ConfigError(server.problem or "server URL is not set")
        url = _usable_url(server.url)
        if url is None:
            raise ConfigError("server URL is not a usable http(s) URL")
        if server.id == "autopilot" and not loopback_url(url):
            raise ConfigError("autopilot URL must be loopback")
        if server.auth == "bearer" and not bearer_transport_allowed(url):
            raise ConfigError("bearer auth requires https or loopback http")
        if server.auth == "bearer":
            if not server.token:
                raise InvalidTokenError("token is missing")
            assert_token_fresh(server.token, now=self._clock())
        return url

    @asynccontextmanager
    async def _connected(
        self,
        server: ResolvedServer,
        correlation_id: str,
    ) -> AsyncIterator[ToolSession]:
        url = self._prepare(server)
        headers = build_headers(
            tenant_id=self._runtime.tenant_id,
            correlation_id=correlation_id,
            token=server.token if server.auth == "bearer" else None,
        )
        try:
            async with self._opener(url, headers, self._runtime.timeout_seconds) as session:
                try:
                    result = await session.initialize()
                except BaseException as exc:
                    mapped = map_transport_error(exc)
                    if mapped is exc:
                        raise
                    raise mapped from exc
                if result.protocolVersion != PINNED_PROTOCOL_VERSION:
                    raise ProtocolRevisionError(
                        "server negotiated a protocol revision other than "
                        + PINNED_PROTOCOL_VERSION
                    )
                yield session
        except BaseException as exc:
            mapped = map_transport_error(exc)
            if mapped is exc:
                raise
            raise mapped from exc

    async def discover(
        self,
        server: ResolvedServer,
        *,
        correlation_id: str,
        refresh: bool = False,
    ) -> Discovery:
        if not refresh and server.url is not None:
            cached = self._cache.get(self._runtime.tenant_id, server.id, server.url)
            if cached is not None:
                return cached
        async with self._connected(server, correlation_id) as session:
            tools = await list_all_tools(session)
        discovery = classify_tools(server.id, tools)
        if server.url is not None:
            self._cache.put(self._runtime.tenant_id, server.id, server.url, discovery)
        return discovery

    async def list_services(self) -> list[Discovery]:
        listed: list[Discovery] = []
        for server in self._runtime.servers:
            listed.append(await self.discover(server, correlation_id=uuid.uuid4().hex))
        return listed

    async def _call_once(
        self,
        server: ResolvedServer,
        tool_name: str,
        namespaced: str,
        arguments: dict[str, JsonValue],
        correlation_id: str,
        classified: list[ExposedTool],
    ) -> CallResult:
        classified.clear()
        discovery = await self.discover(server, correlation_id=correlation_id)
        tool = discovery.exposed_named(tool_name)
        if tool is not None:
            classified.append(tool)
        if tool is None:
            rejected = discovery.rejected_named(tool_name)
            if rejected is None:
                raise UnknownToolError("tool is not advertised")
            if rejected.code == "schema_mismatch":
                raise SchemaMismatchError("tool schema does not match the pinned contract")
            raise ToolNotAllowedError("tool is not allowlisted for read-only calls")
        validate_arguments(tool, arguments)
        timeout = timedelta(seconds=self._runtime.timeout_seconds)
        encoded: dict[str, object] = {key: value for key, value in arguments.items()}
        async with self._connected(server, correlation_id) as session:
            result = await session.call_tool(
                tool_name,
                encoded,
                read_timeout_seconds=timeout,
            )
        payload = _payload(result)
        report = provenance_from(payload, arguments, correlation_id)
        return CallResult(
            tool=namespaced,
            correlation_id=correlation_id,
            provenance=report,
            data=payload,
        )

    async def call(self, namespaced: str, arguments: Mapping[str, JsonValue]) -> CallResult:
        server_id, tool_name = split_tool(namespaced)
        server = self._server(server_id)
        correlation_id = uuid.uuid4().hex
        args = mapping_object(arguments)
        attempt = 0
        classified: list[ExposedTool] = []
        while True:
            try:
                return await self._call_once(
                    server,
                    tool_name,
                    namespaced,
                    args,
                    correlation_id,
                    classified,
                )
            except CallTimeoutError:
                tool = classified[-1] if classified else None
                if tool is None or not tool.idempotent or not tool.read_only or attempt >= 2:
                    raise
                attempt += 1
                await self._sleeper(backoff_seconds(attempt, self._rng))

    async def doctor(self) -> DoctorReport:
        checks = [await self._doctor_one(server) for server in self._runtime.servers]
        return DoctorReport(ok=all(check.ok for check in checks), checks=checks)

    async def _doctor_one(self, server: ResolvedServer) -> DoctorCheck:
        if server.problem or not server.url:
            detail = server.problem or "server URL is not set"
            return _check(server.id, False, "failed", server.auth, "unchecked", "failed", detail)
        try:
            self._prepare(server)
        except ClientError as exc:
            detail = exc.code + ": " + exc.message
            return _check(server.id, False, "failed", server.auth, "unchecked", "failed", detail)
        try:
            discovery = await self.discover(
                server,
                correlation_id=uuid.uuid4().hex,
                refresh=True,
            )
        except ClientError as exc:
            protocol = "failed" if exc.code == "protocol_mismatch" else "unchecked"
            return _check(server.id, False, "failed", server.auth, protocol, "failed", exc.message)
        expected = allowlist_for(server.id)
        missing = sorted(name for name in expected if discovery.exposed_named(name) is None)
        mismatched = sorted(
            item.name
            for item in discovery.rejected
            if item.code == "schema_mismatch" and item.name in expected
        )
        if missing or mismatched:
            return _check(
                server.id,
                False,
                "ok",
                server.auth,
                PINNED_PROTOCOL_VERSION,
                "failed",
                "tool schema does not match the pinned contract",
            )
        return _check(server.id, True, "ok", server.auth, PINNED_PROTOCOL_VERSION, "ok", "ok")


def _check(
    server_id: str,
    ok: bool,
    connectivity: str,
    auth: str,
    protocol: str,
    contract: str,
    detail: str,
) -> DoctorCheck:
    if server_id not in {"autopilot", "btc-insights"}:
        raise UnknownToolError("tool is not advertised")
    if connectivity not in {"ok", "failed"} or contract not in {"ok", "failed"}:
        raise ConfigError("doctor check is not valid")
    return DoctorCheck(
        server_id=server_id,
        ok=ok,
        connectivity=connectivity,
        auth=auth,
        protocol=protocol,
        contract=contract,
        detail=detail,
    )


async def _async_sleep(delay: float) -> None:
    await asyncio.sleep(delay)


@asynccontextmanager
async def _default_opener(
    url: str,
    headers: Mapping[str, str],
    timeout: float,
) -> AsyncIterator[ToolSession]:
    async with open_pinned(url, headers, timeout) as session:
        yield session

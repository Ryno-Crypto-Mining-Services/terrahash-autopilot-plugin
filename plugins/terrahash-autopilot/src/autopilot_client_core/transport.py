"""Streamable HTTP opener. A rejected revision is not echoed on a later request."""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Protocol

import httpx
import mcp.types as types
from mcp.client.streamable_http import streamable_http_client

from autopilot_client_core.errors import SchemaMismatchError
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION
from autopilot_client_core.session import CLIENT_INFO, PinnedSession


class ToolSession(Protocol):
    """The session operations the client uses."""

    async def initialize(self) -> types.InitializeResult: ...

    async def list_tools(
        self,
        *,
        params: types.PaginatedRequestParams | None = None,
    ) -> types.ListToolsResult: ...

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, object] | None = None,
        read_timeout_seconds: timedelta | None = None,
    ) -> types.CallToolResult: ...


class SdkToolSession:
    """Small surface over the pinned SDK session."""

    def __init__(self, session: PinnedSession) -> None:
        self._session = session

    async def initialize(self) -> types.InitializeResult:
        return await self._session.initialize()

    async def list_tools(
        self,
        *,
        params: types.PaginatedRequestParams | None = None,
    ) -> types.ListToolsResult:
        if params is None:
            return await self._session.list_tools()
        return await self._session.list_tools(params=params)

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, object] | None = None,
        read_timeout_seconds: timedelta | None = None,
    ) -> types.CallToolResult:
        return await self._session.call_tool(
            name,
            arguments,
            read_timeout_seconds=read_timeout_seconds,
        )


async def _delete_pinned(client: httpx.AsyncClient, url: str, session_id: str) -> None:
    """End one server session.

    The protocol header is always the pin. A rejected revision is never copied
    onto this follow-up. A failed delete does not replace the call's result.
    """
    headers = {
        "accept": "application/json, text/event-stream",
        "mcp-protocol-version": PINNED_PROTOCOL_VERSION,
        "mcp-session-id": session_id,
    }
    try:
        response = await client.delete(url, headers=headers)
    except Exception:
        return
    await response.aclose()


@asynccontextmanager
async def open_pinned(
    url: str,
    headers: Mapping[str, str],
    timeout: float,
) -> AsyncIterator[SdkToolSession]:
    """Open one streamable HTTP session and delete it on the way out.

    The SDK's own terminate is off. It would copy the server's revision onto
    the delete, including a revision this client has already rejected.
    """
    http_client = httpx.AsyncClient(
        headers=dict(headers),
        timeout=httpx.Timeout(timeout, read=max(timeout, 30.0)),
        follow_redirects=False,
    )
    session_id: str | None = None
    async with http_client:
        try:
            async with streamable_http_client(
                url,
                http_client=http_client,
                terminate_on_close=False,
            ) as (read_stream, write_stream, get_session_id):
                try:
                    async with PinnedSession(
                        read_stream,
                        write_stream,
                        read_timeout_seconds=timedelta(seconds=timeout),
                        client_info=CLIENT_INFO,
                    ) as session:
                        yield SdkToolSession(session)
                finally:
                    session_id = get_session_id()
        finally:
            if session_id:
                await _delete_pinned(http_client, url, session_id)


async def list_all_tools(session: ToolSession) -> list[types.Tool]:
    """Follow tool-list pages, with a hard stop so a cursor cannot loop forever."""
    collected: list[types.Tool] = []
    params: types.PaginatedRequestParams | None = None
    for _ in range(20):
        page = await session.list_tools(params=params)
        collected.extend(page.tools)
        cursor = page.nextCursor
        if not cursor:
            return collected
        params = types.PaginatedRequestParams(cursor=cursor)
    raise SchemaMismatchError("tool list did not finish")

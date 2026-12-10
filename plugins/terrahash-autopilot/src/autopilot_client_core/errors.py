"""Typed failures. Messages are fixed phrases and never include tokens or response bodies."""

from __future__ import annotations

import httpx
from mcp.shared.exceptions import McpError


class ClientError(Exception):
    """Base for failures the CLI can print as a code plus a fixed message."""

    code = "client_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ConfigError(ClientError):
    code = "config"


class ExpiredTokenError(ClientError):
    code = "expired_token"


class InvalidTokenError(ClientError):
    code = "invalid_token"


class CallTimeoutError(ClientError):
    code = "timeout"


class PaymentRequiredError(ClientError):
    code = "payment_required"


class SchemaMismatchError(ClientError):
    code = "schema_mismatch"


class UnknownToolError(ClientError):
    code = "unknown_tool"


class ToolNotAllowedError(ClientError):
    code = "tool_not_allowed"


class ProtocolRevisionError(ClientError):
    code = "protocol_mismatch"


class UpstreamError(ClientError):
    code = "upstream"


def _leaves(exc: BaseException) -> list[BaseException]:
    if isinstance(exc, BaseExceptionGroup):
        found: list[BaseException] = []
        for child in exc.exceptions:
            found.extend(_leaves(child))
        return found
    return [exc]


def _expired_response(response: httpx.Response) -> bool:
    www = response.headers.get("www-authenticate", "")
    try:
        snippet = response.text[:300]
    except Exception:
        snippet = ""
    return "expired" in f"{www}\n{snippet}".lower()


def _from_status(exc: httpx.HTTPStatusError) -> ClientError:
    status = exc.response.status_code
    if status == 402:
        return PaymentRequiredError("payment required")
    if status == 401:
        if _expired_response(exc.response):
            return ExpiredTokenError("token is expired")
        return InvalidTokenError("token was rejected")
    if status == 408:
        return CallTimeoutError("request timed out")
    return UpstreamError("upstream request failed")


def _from_mcp(exc: McpError) -> ClientError:
    message = ""
    error = getattr(exc, "error", None)
    raw = getattr(error, "message", None)
    if isinstance(raw, str):
        message = raw.lower()
    if "timed out" in message or "timeout" in message:
        return CallTimeoutError("request timed out")
    if "unknown tool" in message or "tool not found" in message:
        return UnknownToolError("tool is not advertised")
    return UpstreamError("upstream request failed")


def map_transport_error(exc: BaseException) -> BaseException:
    """Collapse transport failures into one typed error. Bodies are not copied."""
    if isinstance(exc, ClientError):
        return exc
    found = _leaves(exc)
    for item in found:
        if isinstance(item, ClientError):
            return item
    for item in found:
        if isinstance(item, httpx.HTTPStatusError):
            return _from_status(item)
    for item in found:
        if isinstance(item, TimeoutError | httpx.TimeoutException):
            return CallTimeoutError("request timed out")
    for item in found:
        if isinstance(item, httpx.RequestError):
            return UpstreamError("upstream request failed")
    for item in found:
        if isinstance(item, McpError):
            return _from_mcp(item)
    for item in found:
        if isinstance(item, RuntimeError) and "Invalid structured content" in str(item):
            return SchemaMismatchError("tool result did not match its output schema")
    return exc

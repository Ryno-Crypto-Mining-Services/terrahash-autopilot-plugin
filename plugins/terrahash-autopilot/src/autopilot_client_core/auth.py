"""Local token checks. The payload is decoded and not verified, and it is not logged."""

from __future__ import annotations

import base64
import json
from collections.abc import Mapping

from autopilot_client_core.errors import ConfigError, ExpiredTokenError


def assert_token_fresh(token: str, *, now: float) -> None:
    """Reject a JWT whose `exp` is already past. Opaque tokens are left to the server."""
    parts = token.split(".")
    if len(parts) != 3:
        return
    padded = parts[1] + "=" * (-len(parts[1]) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return
    if not isinstance(payload, dict):
        return
    exp = payload.get("exp")
    if isinstance(exp, bool) or not isinstance(exp, int | float):
        return
    if exp <= now:
        raise ExpiredTokenError("token is expired")


def header_value(name: str, value: str) -> str:
    """Reject header values that could split a request."""
    if not value or any(char in value for char in "\r\n\x00"):
        raise ConfigError(f"{name} is not a usable header value")
    return value


def build_headers(
    *,
    tenant_id: str,
    correlation_id: str,
    token: str | None,
) -> dict[str, str]:
    """Build per-call headers. The tenant header is traceability, not authority."""
    headers = {
        "X-Autopilot-Tenant-Id": header_value("tenant id", tenant_id),
        "X-Correlation-Id": header_value("correlation id", correlation_id),
    }
    if token is not None:
        headers["Authorization"] = "Bearer " + header_value("token", token)
    return headers


def require_tenant(environ: Mapping[str, str], tenant_env: str) -> str:
    tenant = environ.get(tenant_env, "").strip()
    if not tenant:
        raise ConfigError("tenant id is not set")
    return header_value("tenant id", tenant)

"""Operator config. Files name environment variables and do not hold secrets."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from autopilot_client_core.auth import require_tenant
from autopilot_client_core.errors import ConfigError, ProtocolRevisionError
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION

ServerId = Literal["autopilot", "btc-insights"]

DEFAULT_CONFIG_TEXT = """\
version: 1
protocol: "2025-06-18"
tenant_env: AUTOPILOT_TENANT_ID
cache_ttl_seconds: 30
timeout_seconds: 10
servers:
  - id: autopilot
    url_env: AUTOPILOT_MCP_URL
    auth: none
  - id: btc-insights
    url_env: BTC_INSIGHTS_MCP_URL
    auth: bearer
    token_env: BTC_INSIGHTS_MCP_TOKEN
"""


class ServerConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: ServerId
    url_env: str
    auth: Literal["none", "bearer"]
    token_env: str | None = None

    @model_validator(mode="after")
    def _auth_env(self) -> ServerConfig:
        if self.auth == "bearer" and not self.token_env:
            raise ValueError("bearer auth needs token_env")
        if self.auth == "none" and self.token_env is not None:
            raise ValueError("none auth has no token")
        return self


class ClientConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal[1]
    protocol: Literal["2025-06-18"]
    tenant_env: str
    cache_ttl_seconds: int = Field(default=30, ge=0, le=3600)
    timeout_seconds: float = Field(default=10, gt=0, le=120)
    servers: list[ServerConfig] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def _both_servers(self) -> ClientConfig:
        ids = [server.id for server in self.servers]
        if set(ids) != {"autopilot", "btc-insights"}:
            raise ValueError("config must name autopilot and btc-insights")
        return self


class ResolvedServer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: ServerId
    url: str | None
    auth: Literal["none", "bearer"]
    token: str | None
    problem: str | None


class Runtime(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenant_id: str
    timeout_seconds: float
    cache_ttl_seconds: int
    servers: list[ResolvedServer]


def load_config(path: Path) -> ClientConfig:
    """Load config. A wrong protocol revision is a fixed error and is not echoed."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ConfigError("config is not valid") from None
    try:
        loaded = yaml.safe_load(text)
    except yaml.YAMLError:
        raise ConfigError("config is not valid") from None
    if not isinstance(loaded, dict):
        raise ConfigError("config must be a mapping")
    if loaded.get("protocol") != PINNED_PROTOCOL_VERSION:
        raise ProtocolRevisionError("config protocol must be " + PINNED_PROTOCOL_VERSION)
    try:
        return ClientConfig.model_validate(loaded)
    except ValidationError:
        raise ConfigError("config is not valid") from None


_LOOPBACK_HTTP_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})


def _usable_url(raw: str) -> str | None:
    parsed = urlsplit(raw.strip())
    if parsed.scheme not in {"http", "https"} or parsed.hostname is None:
        return None
    if parsed.username is not None or parsed.password is not None:
        return None
    if parsed.hostname == "":
        return None
    return raw.strip()


def _host(url: str) -> str:
    hostname = urlsplit(url.strip()).hostname
    if hostname is None:
        return ""
    return hostname.lower()


def loopback_url(url: str) -> bool:
    """True for http or https on 127.0.0.1, ::1, or localhost."""
    parsed = urlsplit(url.strip())
    return parsed.scheme in {"http", "https"} and _host(url) in _LOOPBACK_HTTP_HOSTS


def bearer_transport_allowed(url: str) -> bool:
    """Bearer tokens go to https, or to loopback http only."""
    parsed = urlsplit(url.strip())
    host = _host(url)
    if parsed.scheme == "https" and host:
        return True
    return parsed.scheme == "http" and host in _LOOPBACK_HTTP_HOSTS


def resolve_runtime(config: ClientConfig, environ: Mapping[str, str]) -> Runtime:
    """Resolve env names. Missing URLs stay on the server as a problem, not a secret."""
    tenant_id = require_tenant(environ, config.tenant_env)
    resolved: list[ResolvedServer] = []
    for server in config.servers:
        raw_url = environ.get(server.url_env, "").strip()
        problem: str | None = None
        url: str | None = None
        if not raw_url:
            problem = "server URL is not set"
        else:
            url = _usable_url(raw_url)
            if url is None:
                problem = "server URL is not a usable http(s) URL"
            elif server.id == "autopilot" and not loopback_url(url):
                problem = "autopilot URL must be loopback"
                url = None
            elif server.auth == "bearer" and not bearer_transport_allowed(url):
                problem = "bearer auth requires https or loopback http"
                url = None
        token: str | None = None
        if server.auth == "bearer":
            token_env = server.token_env or ""
            token = environ.get(token_env, "").strip() or None
        resolved.append(
            ResolvedServer(
                id=server.id,
                url=url,
                auth=server.auth,
                token=token,
                problem=problem,
            )
        )
    order = {"autopilot": 0, "btc-insights": 1}
    resolved.sort(key=lambda item: order[item.id])
    return Runtime(
        tenant_id=tenant_id,
        timeout_seconds=config.timeout_seconds,
        cache_ttl_seconds=config.cache_ttl_seconds,
        servers=resolved,
    )


def mcp_servers_document(config: ClientConfig) -> dict[str, object]:
    """Host mcpServers entries. URL placeholders only, and no protocol revision.

    No Authorization header. A host cannot enforce the bearer transport rule,
    so it must not attach the BTC Insights token. The supported client is
    autopilot-plugin.
    """
    servers: dict[str, object] = {}
    for server in config.servers:
        servers[server.id] = {"url": "${" + server.url_env + "}"}
    return {"mcpServers": servers}

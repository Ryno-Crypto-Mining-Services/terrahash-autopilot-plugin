"""Tool-metadata cache. Keys include the tenant and the endpoint. Tokens are not stored.

Stored discoveries are copies. A caller can change the object it received without
changing the next authorization decision.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

from autopilot_client_core.models import Discovery


@dataclass
class _Entry:
    expires_at: float
    discovery: Discovery


class DiscoveryCache:
    """TTL cache of advertised tool metadata for one process."""

    def __init__(
        self,
        ttl_seconds: float,
        *,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._ttl = ttl_seconds
        self._clock = clock or time.monotonic
        self._items: dict[tuple[str, str, str], _Entry] = {}

    def get(self, tenant_id: str, server_id: str, url: str) -> Discovery | None:
        key = (tenant_id, server_id, url)
        entry = self._items.get(key)
        if entry is None:
            return None
        if entry.expires_at <= self._clock():
            del self._items[key]
            return None
        return entry.discovery.model_copy(deep=True)

    def put(self, tenant_id: str, server_id: str, url: str, discovery: Discovery) -> None:
        self._items[(tenant_id, server_id, url)] = _Entry(
            self._clock() + self._ttl,
            discovery.model_copy(deep=True),
        )

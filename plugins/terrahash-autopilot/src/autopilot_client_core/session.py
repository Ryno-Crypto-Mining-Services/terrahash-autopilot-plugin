"""MCP session that sends the pinned revision and rejects every other answer."""

from __future__ import annotations

import mcp.types as types
from mcp.client.session import ClientSession

from autopilot_client_core.errors import ProtocolRevisionError
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION
from autopilot_client_core.version import __version__

CLIENT_INFO = types.Implementation(name="autopilot-client-core", version=__version__)


class PinnedSession(ClientSession):
    """Subclass of the pinned SDK session. Does not call the SDK initialize."""

    async def initialize(self) -> types.InitializeResult:
        result = await self.send_request(
            types.ClientRequest(
                types.InitializeRequest(
                    params=types.InitializeRequestParams(
                        protocolVersion=PINNED_PROTOCOL_VERSION,
                        capabilities=types.ClientCapabilities(
                            sampling=None,
                            elicitation=None,
                            experimental=None,
                            roots=None,
                            tasks=None,
                        ),
                        clientInfo=self._client_info,
                    ),
                )
            ),
            types.InitializeResult,
        )
        if result.protocolVersion != PINNED_PROTOCOL_VERSION:
            raise ProtocolRevisionError(
                "server negotiated a protocol revision other than " + PINNED_PROTOCOL_VERSION
            )
        self._server_capabilities = result.capabilities
        await self.send_notification(types.ClientNotification(types.InitializedNotification()))
        return result

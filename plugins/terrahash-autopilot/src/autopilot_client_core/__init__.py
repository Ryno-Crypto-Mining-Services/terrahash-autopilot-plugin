"""Direct client for the Autopilot and BTC Insights MCP servers."""

from autopilot_client_core.client import AutopilotClient
from autopilot_client_core.protocol import PINNED_PROTOCOL_VERSION
from autopilot_client_core.version import __version__

__all__ = ["AutopilotClient", "PINNED_PROTOCOL_VERSION", "__version__"]

"""Default-deny tool policy. Names are copied from the servers and checked in tests."""

from __future__ import annotations

import re

from autopilot_client_core.errors import UnknownToolError

ServerId = str

AUTOPILOT_TOOLS: frozenset[str] = frozenset(
    {
        "estimate_mining_profitability",
        "network_market_brief",
    }
)
BTC_INSIGHTS_TOOLS: frozenset[str] = frozenset(
    {
        "get_current_hashprice",
        "get_hashprice",
        "get_hashprice_volatility",
        "get_network_hashrate",
        "get_network_difficulty",
        "get_network_difficulty_adjustment",
        "get_network_overview",
        "get_asic_models",
        "get_asic_energy_calc",
        "calculate_mining_economics",
        "get_coingecko_btc_price",
    }
)

# Required input fields the advertised schema must still declare.
PINNED_REQUIRED: dict[tuple[str, str], frozenset[str]] = {
    ("autopilot", "estimate_mining_profitability"): frozenset(),
    ("autopilot", "network_market_brief"): frozenset({"question"}),
    ("btc-insights", "get_current_hashprice"): frozenset({"currency", "hashunit"}),
}

_BLOCKED_TOKENS = frozenset(
    {
        "firmware",
        "power",
        "shell",
        "transfer",
        "withdraw",
        "payment",
        "trade",
        "treasury",
    }
)
_BLOCKED_PHRASES = (
    "configure_miner",
    "configure_pool",
    "configure_cooling",
    "configure_network",
    "execute_payment",
    "execute_trade",
    "execute_withdrawal",
    "execute_treasury",
    "run_shell",
)


def allowlist_for(server_id: str) -> frozenset[str]:
    if server_id == "autopilot":
        return AUTOPILOT_TOOLS
    if server_id == "btc-insights":
        return BTC_INSIGHTS_TOOLS
    raise UnknownToolError("tool is not advertised")


def name_blocked(name: str) -> bool:
    """True when the tool name is a control, payment, or shell action."""
    lowered = name.lower()
    tokens = set(re.split(r"[^a-z0-9]+", lowered))
    if tokens & _BLOCKED_TOKENS:
        return True
    return any(phrase in lowered for phrase in _BLOCKED_PHRASES)

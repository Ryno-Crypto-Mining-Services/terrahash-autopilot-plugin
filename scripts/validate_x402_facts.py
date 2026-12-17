#!/usr/bin/env python3
"""Fail when plugin docs/skills drift from live paid MCP x402 facts."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAID_URL = "https://x402.rynocrypto.com/v1/paid/mcp/btc-insights"
NETWORK = "eip155:8453"
AMOUNT_ATOMIC = "5000"
AMOUNT_USD = "$0.005"
PAY_TO = "0x52d046b281e630aA20f89E7e82d9B1F5cBc0CaC4"
LISTING_URL = "https://agentic.market/services/x402-rynocrypto-com"

PAID_TOOLS = (
    "get_braiins_spot_orderbook",
    "get_braiins_spot_trades",
    "get_braiins_spot_bars",
    "get_braiins_spot_stats",
    "get_braiins_spot_settings",
    "get_derivatives_orderbook",
    "get_pool_hashrate",
    "get_network_overview",
)

# Files that must stay aligned with the live paid offer.
CHECKED_PATHS = (
    ROOT / "docs" / "x402-paid-mcp-facts.md",
    ROOT / "docs" / "production-endpoints.md",
    ROOT / "docs" / "x402-wallet.md",
    ROOT / "README.md",
    ROOT / "plugins" / "terrahash-autopilot" / "rules" / "terrahash-boundaries.mdc",
    ROOT / "plugins" / "terrahash-autopilot" / "fixtures" / "mcp.example.json",
    ROOT
    / "plugins"
    / "terrahash-autopilot"
    / "skills"
    / "connect-btc-insights-mcp"
    / "SKILL.md",
    ROOT
    / "plugins"
    / "terrahash-autopilot"
    / "skills"
    / "discover-terrahash-listing"
    / "SKILL.md",
)

# Stale paid-MCP session offer — must not reappear in checked surfaces.
STALE_PATTERNS = (
    (re.compile(r"1-hour session", re.IGNORECASE), "stale 1-hour session pricing"),
    (
        re.compile(r"X-TerraHash-Session-Token"),
        "stale session-token pricing (paid MCP is per-call)",
    ),
    (
        re.compile(r"\$0\.001\s+per\s+call", re.IGNORECASE),
        "stale $0.001 per-call figure",
    ),
    (
        re.compile(
            r"(?:all|for)\s+38\s+tools|schemas for 38 tools|returns input schemas for 38",
            re.IGNORECASE,
        ),
        "stale 38-tool public advertisement",
    ),
    (
        re.compile(
            r"Exact\s+\*\*10000\*\*|amount\s+\*\*10000\*\*|Exact 10000 atomic",
            re.IGNORECASE,
        ),
        "stale Exact 10000 paid-MCP amount",
    ),
    (
        re.compile(
            r"10000\s+atomic USDC \(\*\*\$0\.01\*\*\)|"
            r"10000\s+atomic USDC \(\$0\.01\)|"
            r"Exact \*\*\$0\.01\*\*\s*/\s*10000",
            re.IGNORECASE,
        ),
        "stale $0.01 / 10000 paid-MCP session price",
    ),
)


def _fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def _require(text: str, needle: str, path: Path, label: str) -> None:
    if needle not in text:
        _fail(f"{path.relative_to(ROOT)}: missing {label}: {needle}")


def main() -> None:
    facts_path = ROOT / "docs" / "x402-paid-mcp-facts.md"
    if not facts_path.is_file():
        _fail(f"missing {facts_path.relative_to(ROOT)}")

    for path in CHECKED_PATHS:
        if not path.is_file():
            _fail(f"missing checked file: {path.relative_to(ROOT)}")
        text = path.read_text(encoding="utf-8")
        for pattern, label in STALE_PATTERNS:
            if pattern.search(text):
                _fail(f"{path.relative_to(ROOT)}: {label}")

        # Paid URL and network belong everywhere we document the offer.
        _require(text, PAID_URL, path, "paid MCP URL")
        _require(text, NETWORK, path, "Base network")

        # Pricing + payTo must appear on the human SoT surfaces and the
        # host-facing boundaries / connect skill (not every changelog line).
        pricing_paths = {
            facts_path,
            ROOT / "docs" / "production-endpoints.md",
            ROOT / "README.md",
            ROOT
            / "plugins"
            / "terrahash-autopilot"
            / "rules"
            / "terrahash-boundaries.mdc",
            ROOT
            / "plugins"
            / "terrahash-autopilot"
            / "skills"
            / "connect-btc-insights-mcp"
            / "SKILL.md",
            ROOT
            / "plugins"
            / "terrahash-autopilot"
            / "skills"
            / "discover-terrahash-listing"
            / "SKILL.md",
            ROOT / "plugins" / "terrahash-autopilot" / "fixtures" / "mcp.example.json",
            ROOT / "docs" / "x402-wallet.md",
        }
        if path in pricing_paths:
            _require(text, AMOUNT_ATOMIC, path, "atomic amount 5000")
            _require(text, AMOUNT_USD, path, "USD amount $0.005")
            if PAY_TO.lower() not in text.lower():
                _fail(f"{path.relative_to(ROOT)}: missing payTo {PAY_TO}")

        if path in {facts_path, ROOT / "docs" / "production-endpoints.md", ROOT / "README.md"}:
            for tool in PAID_TOOLS:
                _require(text, tool, path, f"paid tool {tool}")
            _require(text, LISTING_URL, path, "Agentic Market listing URL")
            if "exactly **8**" not in text.lower() and "exactly 8" not in text.lower():
                # facts + production-endpoints + README must state the count.
                if "exactly **8**" not in text and "Exactly **8**" not in text:
                    if "exactly 8" not in text and "Exactly 8" not in text:
                        _fail(f"{path.relative_to(ROOT)}: missing exactly-8 tool count")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if re.search(r"(?:all|for)\s+38\s+tools|schemas for 38 tools", readme, re.I):
        _fail("README.md: agent prompt or body still advertises 38 tools")
    for tool in PAID_TOOLS:
        if tool not in readme:
            _fail(f"README.md: missing paid tool {tool}")

    print(
        f"OK: x402 facts locked ({AMOUNT_USD} / {AMOUNT_ATOMIC} atomic, "
        f"{len(PAID_TOOLS)} tools, per-call, {NETWORK})"
    )


if __name__ == "__main__":
    main()

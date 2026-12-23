#!/usr/bin/env python3
"""ENG-109 listing-gap checks. No live MCP calls."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = ROOT / "plugins" / "terrahash-autopilot"
PLUGIN_JSON = PLUGIN_ROOT / ".cursor-plugin" / "plugin.json"
MCP_JSON = PLUGIN_ROOT / "mcp.json"
DOT_MCP_JSON = PLUGIN_ROOT / ".mcp.json"
LOGO = PLUGIN_ROOT / "assets" / "terrahash-autopilot-logo.png"
ROOT_README = ROOT / "README.md"
PLUGIN_README = PLUGIN_ROOT / "README.md"
CUSTOMER_URL = "https://mcp-gateway.rynocrypto.com/registry/btc-insights/"


class TestListingGaps(unittest.TestCase):
    def test_autopilot_url_is_declared_but_not_required(self) -> None:
        plugin = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
        variables = plugin["variables"]
        self.assertIn("AUTOPILOT_MCP_URL", variables["properties"])
        self.assertNotIn("AUTOPILOT_MCP_URL", variables["required"])
        self.assertIn("BTC_INSIGHTS_MCP_URL", variables["required"])
        self.assertEqual(
            variables["properties"]["BTC_INSIGHTS_MCP_URL"]["default"],
            CUSTOMER_URL,
        )

    def test_plugin_manifest_does_not_advertise_paid_x402(self) -> None:
        text = PLUGIN_JSON.read_text(encoding="utf-8")
        self.assertNotIn("x402.rynocrypto.com", text)
        self.assertNotIn("/v1/paid/mcp/btc-insights", text)

    def test_logo_is_square_png(self) -> None:
        plugin = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
        self.assertEqual(plugin["logo"], "assets/terrahash-autopilot-logo.png")
        data = LOGO.read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        self.assertEqual(width, height)
        self.assertGreaterEqual(width, 48)
        self.assertFalse((PLUGIN_ROOT / "assets" / "logo.jpg").exists())

    def test_privacy_and_terms_are_linked(self) -> None:
        for path in (ROOT_README, PLUGIN_README):
            text = path.read_text(encoding="utf-8")
            self.assertIn("https://rynocrypto.com/privacy/", text)
            self.assertIn("https://rynocrypto.com/terms/", text)

    def test_agents_window_and_cli_mcp_files_match(self) -> None:
        self.assertTrue(MCP_JSON.is_file())
        self.assertTrue(DOT_MCP_JSON.is_file())
        self.assertEqual(MCP_JSON.read_bytes(), DOT_MCP_JSON.read_bytes())
        raw = MCP_JSON.read_text(encoding="utf-8")
        self.assertNotIn("http://", raw)
        self.assertNotIn("https://", raw)
        self.assertIn("${BTC_INSIGHTS_MCP_URL}", raw)
        self.assertNotIn("AUTOPILOT_MCP_URL", raw)
        self.assertNotIn('"autopilot"', raw)
        mcp = json.loads(raw)
        self.assertEqual(set(mcp["mcpServers"]), {"btc-insights"})

    def test_reviewer_doc_exists_without_secret_prompts(self) -> None:
        path = ROOT / "docs" / "marketplace-reviewer.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn(CUSTOMER_URL, text)
        self.assertIn("https://rynocrypto.com/privacy/", text)
        self.assertIn("https://rynocrypto.com/terms/", text)
        self.assertIn("AUTOPILOT_MCP_URL", text)
        self.assertIn("does not create a", text)
        self.assertIn("Open item:", text)
        self.assertIn("host's own OAuth prompt", text)
        self.assertNotIn("Internal: evidence", text)
        self.assertNotIn("Internal: evidence and open items", text)


if __name__ == "__main__":
    unittest.main()

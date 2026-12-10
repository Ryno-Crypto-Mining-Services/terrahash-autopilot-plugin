# Changelog

All notable changes to this project are documented in this file.

## [0.1.0] — Unreleased

### Added

- `docs/endpoints.md` — customer registry URL versus operator loopback/Tailscale.
- Claude Desktop fixtures: `fixtures/claude-desktop.mcp-remote.example.json`
  (pinned `mcp-remote@0.17.4`), `fixtures/claude-custom-connector.example.md`.
- Host matrix for Claude Custom Connectors, ChatGPT/Grok packaging honesty,
  and OpenClaw docs-only notes.
- `docs/hermes.md` + `fixtures/hermes-mcp.example.yaml` — Hermes free OBO
  `mcp_servers` config. Paid MCP is documented; this plugin does not pay.
- `docs/chatgpt.md` — ChatGPT packaging research (Custom MCP vs Agent Plugins;
  no package invented). Light stubs: `docs/grok.md`, `docs/openclaw.md`.
- MCP-remote pin rules in `scripts/validate_mcp_json.py` with unit tests under
  `tests/` (exact `mcp-remote@0.17.4`, reject mutable tags, `-c`/`--call`,
  and non-first positional packages).
- Cursor Plugin scaffold (`.cursor-plugin/plugin.json`, `mcp.json` placeholders).
- Published `autopilot-client-core` (`autopilot-plugin`) under `plugins/terrahash-autopilot`, copied from terrahash-autopilot `66c477fc3721ddf0b79f5dcd0c412b524cf51f7e`. MCP pin stays `2025-06-18`.
- Plugin store index at `.cursor-plugin/marketplace.json`, pointing at that plugin directory.
- Six host skills for Autopilot MCP/A2A and BTC Insights MCP read surfaces.
- Thin `AGENTS.md` mirrors (`CLAUDE.md`, Copilot instructions, boundaries rule).
- Docs: hosts, security/provenance, protocol pin mirror.
- Stdlib validators + SHA-pinned CI (`validate` + `detect-secrets`).
- Apache-2.0 `LICENSE`.

### Changed

- Docs and host guidance aligned to production BTC Insights MCP via x402:
  canonical `x402.rynocrypto.com` paid MCP path (Exact **$0.001** / 1000 atomic
  on `eip155:8453`), free registry `mcp-gateway.rynocrypto.com`, and
  `get_network_hashrate` as the verified paid canary tool. See
  `docs/production-endpoints.md`. Shipped `mcp.json` remains placeholders.

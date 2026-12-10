# Changelog

All notable changes to this project are documented in this file.

## [0.1.0] — Unreleased

### Changed

- Docs and host guidance aligned to production BTC Insights MCP via x402:
  canonical `x402.rynocrypto.com` paid MCP path (Exact **$0.001** / 1000 atomic
  on `eip155:8453`), free registry `mcp-gateway.rynocrypto.com`, and
  `get_network_hashrate` as the verified paid canary tool. See
  `docs/production-endpoints.md`. Shipped `mcp.json` remains placeholders.

### Added

- Cursor Plugin scaffold (`.cursor-plugin/plugin.json`, `mcp.json` placeholders).
- Published `autopilot-client-core` (`autopilot-plugin`) under `plugins/terrahash-autopilot`, copied from terrahash-autopilot `66c477fc3721ddf0b79f5dcd0c412b524cf51f7e`. MCP pin stays `2025-06-18`.
- Plugin store index at `.cursor-plugin/marketplace.json`, pointing at that plugin directory.
- Six host skills for Autopilot MCP/A2A and BTC Insights MCP read surfaces.
- Thin `AGENTS.md` mirrors (`CLAUDE.md`, Copilot instructions, boundaries rule).
- Docs: hosts, security/provenance, protocol pin mirror.
- Stdlib validators + SHA-pinned CI (`validate` + `detect-secrets`).
- Apache-2.0 `LICENSE`.

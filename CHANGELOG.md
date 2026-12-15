# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Added

- Host skill `discover-terrahash-listing` for the Agentic Market listing
  <https://agentic.market/services/x402-rynocrypto-com>. The client still
  detects HTTP 402 and does not pay.

### Changed

- README agent prompt points at <https://discovery.rynocrypto.com/> and
  `/skills/terrahash-btc-insights/SKILL.md`. It matches that site's
  suggested prompt and does not state a price. `tools/list` on the paid
  path returns input schemas for 38 tools. A `tools/call` with invalid
  arguments is HTTP 400 JSON-RPC `-32602` before any payment.
- Paid BTC Insights MCP (`POST /v1/paid/mcp/btc-insights`): Exact **$0.01** /
  10000 atomic USDC on `eip155:8453` buys a 1-hour session of 10 `tools/call`
  ($0.001 per call). The Worker returns `X-TerraHash-Session-Token`; send it
  on later calls. `initialize`, `tools/list`, and `ping` are free (gateway);
  only `tools/call` is paid. Stock streamable-HTTP MCP clients
  (`Accept: application/json, text/event-stream`) are supported. Source:
  terrahash-cloudflare PR #110 (`f507e8a`). Merge these docs after that
  gateway change is deployed to production.

## [0.1.0] — Unreleased

### Added

- Repository README hero banner (`assets/terrahash-autopilot-hero.jpg`) and
  hex logo (`plugins/terrahash-autopilot/assets/logo.jpg`), referenced from
  the plugin manifest `logo` field.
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
- Reject stdio `env.npm_config_*` (L6) and `%VAR%` URL placeholders (L7).
- Allow legitimate URL `%HH` encodings; decode then reject residual `%` / bang
  forms (C1/C2/L7/L10), including `%25HOST%25` and hex-leading `%A0HOST%`.
  Closed `!VAR!` checked post-decode; unclosed bang raw-only (allow `%21docs`).
  Reject ambiguous `%HH%` in host/query (e.g. `%AB%CD`); allow path C1 encodings.
- Deny stdio env `NODE_OPTIONS`/`LD_PRELOAD`/`PATH`/`DYLD_*`/`npm_config_*` plus
  `NODE_PATH`/`LD_LIBRARY_PATH`/`BASH_ENV`/`ENV`/`PYTHONPATH`/`JAVA_TOOL_OPTIONS`
  (L8); normalize dashed/ZWSP keys (L9).

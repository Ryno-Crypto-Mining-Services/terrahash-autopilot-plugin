# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

Targets Autopilot client-core **0.1.0** copied from `terrahash-autopilot`
`packages/client-core` at `66c477fc3721ddf0b79f5dcd0c412b524cf51f7e`
(`apps/autopilot-mcp` 0.1.0 evidence SHA
`5d5fb3e952bbe2df50ea2453f9bb309f17796d72`). MCP pin stays `2025-06-18`.

### Added

- Grok/xAI listing-gap package updates (ENG-109): optional
  `AUTOPILOT_MCP_URL`, public BTC Insights registry default, square PNG
  logo, privacy/terms README links, dual `mcp.json` + `.mcp.json`, and
  [`docs/marketplace-reviewer.md`](docs/marketplace-reviewer.md). The
  reviewer doc follows the reviewer-facing Technical Writer draft, links
  privacy and terms, and leaves the reviewer-account step as an open item.
- Host skill `discover-terrahash-listing` for the Agentic Market listing
  <https://agentic.market/services/x402-rynocrypto-com>. The client still
  detects HTTP 402 and does not pay.
- `docs/x402-paid-mcp-facts.md` plus `scripts/validate_x402_facts.py` so
  README / skills / boundaries cannot silently drift from the live paid
  offer.

### Changed

- Plugin manifest logo now points at
  `assets/terrahash-autopilot-logo.png` (1600x1600 RGB PNG on a solid dark
  plate). Marketplace metadata no longer advertises the paid x402 URL.
- Shipped `mcp.json` and `.mcp.json` now expose only the customer
  `btc-insights` server. Leaving the operator Autopilot server in those
  files made hosts interpolate unset `${AUTOPILOT_MCP_URL}` as a literal
  URL. Operators still use `fixtures/mcp.example.json` for loopback.
- README agent prompt, skills, and production docs match live paid MCP:
  Exact **$0.005** / **5000** atomic USDC on `eip155:8453` **per
  `tools/call`** (no session), payTo
  `0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6`, paid URL
  `https://x402.rynocrypto.com/v1/paid/mcp/btc-insights`, exactly **8**
  public gateway tools. Do not advertise 38 tools as publicly callable.
  Invalid `tools/call` arguments remain HTTP 400 JSON-RPC `-32602` before
  payment.
- Paid MCP x402 `payTo` wallet switched from
  `0x52d046b281e630aA20f89E7e82d9B1F5cBc0CaC4` (last4 `CaC4`) to
  `0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6` (last4 `22C6`) across
  docs, rules, skills, fixtures, and `scripts/validate_x402_facts.py`.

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

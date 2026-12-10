# Host support matrix

Honest MVP support for connecting hosts to Autopilot / BTC Insights. Packaging
formats beyond Cursor are **docs-only** until verified separately.

| Host | MVP support | Mechanism |
|---|---|---|
| **Cursor** | Primary | Store index `.cursor-plugin/marketplace.json` → `plugins/terrahash-autopilot/` (manifest, `skills/`, `rules/`, `mcp.json`, `autopilot-plugin`) |
| **Claude Code** | Secondary | Clone or copy `plugins/terrahash-autopilot/skills/`; follow `AGENTS.md` / `CLAUDE.md`. No root Agent Plugins `plugin.json` |
| **ChatGPT** | Docs-only | Configure as a generic MCP client against operator-supplied URLs |
| **Hermes** | Docs-only | Same: MCP/A2A client config from skills; no Hermes-specific package here |
| **OpenClaw** | Docs-only | Same as Hermes |
| **Grok / xAI** | Docs-only | Generic MCP client notes only; no proprietary packaging verified |

Autopilot Nexus (LibreChat) web UI is **out of MVP** (founder Phase D deferred).

## Cursor

1. Import this repository as a team marketplace (index
   `.cursor-plugin/marketplace.json`) and install `terrahash-autopilot`, or copy
   `plugins/terrahash-autopilot` to `~/.cursor/plugins/local/terrahash-autopilot`.
2. Install the direct client when you want the pinned negotiator:
   `python3 -m pip install "./plugins/terrahash-autopilot"`, then `autopilot-plugin`.
3. Set `AUTOPILOT_MCP_URL` and `BTC_INSIGHTS_MCP_URL` under Plugins → Configure.
4. Prefer loopback during local development:
   - Autopilot MCP: `http://127.0.0.1:18100/mcp`
   - Autopilot A2A (not via mcp.json): `http://127.0.0.1:18101/`
5. Production customer paths (verified; see
   [`production-endpoints.md`](./production-endpoints.md)):
   - Free / OBO BTC Insights:
     `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
   - Paid MCP via x402:
     `POST https://x402.rynocrypto.com/v1/paid/mcp/btc-insights`
   - Customers never Tailscale.
6. Tailscale MagicDNS pattern (operator-private / diagnostics only):
   `http://terrahash-autopilot-mcp.<tailnet>:18100/mcp`

## Claude Code

Copy or submodule `plugins/terrahash-autopilot/skills/` into a project that Claude Code can load.
Keep `AGENTS.md` as the policy pointer. Dual Agent Plugins root manifest is
deferred (Cursor-first).

## Generic MCP clients (ChatGPT / Hermes / OpenClaw / Grok)

Point the client's MCP HTTP transport at operator-approved URLs. For
production BTC Insights, prefer the public registry or paid x402 MCP path in
[`production-endpoints.md`](./production-endpoints.md). Use skill docs for
tool names and provenance rules. Do not assume marketplace install paths or
proprietary auth headers unless documented upstream.

## A2A clients

Autopilot A2A listens separately (local default `:18101`). Use the
`connect-autopilot-a2a` skill. Do **not** treat BTC Insights as an A2A agent —
upstream documents design cards only; runtime is not implemented.

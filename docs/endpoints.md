# Approved endpoints (host connectors)

Customer traffic uses **mcp-gateway-registry** over public HTTPS. Tailscale and
loopback are operator/debug only. This file records what Project preferences
already authorize — it does not invent new DNS.

## Customer path (preferred)

| Surface | URL | Status |
|---|---|---|
| Registry origin | `https://mcp-gateway.rynocrypto.com` | Canonical public registry |
| BTC Insights MCP (OBO) | `https://mcp-gateway.rynocrypto.com/registry/btc-insights/` | Live for initialize / `tools/list` (prefs 2026-11-23) |
| Keycloak issuer | `https://mcp-gateway.rynocrypto.com/realms/mcp-gateway` | IdP for OBO / client auth |

Set host variable `BTC_INSIGHTS_MCP_URL` to the BTC Insights registry URL above
for customer-facing Claude / Cursor / generic MCP clients.

## Operator / debug only (not for customers)

| Surface | Example | Notes |
|---|---|---|
| Autopilot MCP loopback | `http://127.0.0.1:18100/mcp` | Local adapter default |
| Autopilot A2A loopback | `http://127.0.0.1:18101/` | Not via `mcp.json` |
| BTC Insights loopback | `http://127.0.0.1:18000/mcp` | Operator-chosen local port in fixtures |
| Tailscale MagicDNS pattern | `http://terrahash-autopilot-mcp.<tailnet>:18100/mcp` | Enrolled operators only; **customers never Tailscale** |

## Not customer MCP product URLs

Do not point host MCP clients at Worker URLs, Nexus origin, or Tailscale as the
primary discovery path. x402 Workers advertise/settle through the registry plane;
paid session sale depends on Gate 2 (Cloudflare) work and is **not** claimed
ready by this plugin.

## Autopilot MCP / A2A public listing

Autopilot deploy registration artifacts remain `publishable: false`. Do **not**
claim a public Autopilot MCP or A2A Custom Connector URL until Elvis approves a
listed registry path. Keep `AUTOPILOT_MCP_URL` as an operator-supplied variable
(loopback / private) until then.

## Paid path dependency

Revenue MCP (x402 session → registry → BTC Insights) depends on Gate 2 paid
settle (Project Cloudflare PR #85 and related). Free OBO connector documentation
does **not** wait on Gate 2. Do not document unpaid origin bypass.

Hermes-specific free vs paid split: [`hermes.md`](./hermes.md).

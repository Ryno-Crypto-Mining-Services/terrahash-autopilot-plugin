# Production endpoints (verified)

Verified public production facts for BTC Insights MCP and x402. Shipped
plugin `mcp.json` and `.mcp.json` use the `${BTC_INSIGHTS_MCP_URL}`
placeholder. Operators who need Autopilot MCP still set
`AUTOPILOT_MCP_URL`. Do not invent additional FQDNs. Do not paste secrets
or unpaid origin bypasses.

Plugin-facing paid-MCP constants (amount, payTo, exactly 8 tools) are also
locked in [`x402-paid-mcp-facts.md`](./x402-paid-mcp-facts.md) and checked by
`scripts/validate_x402_facts.py` so README / skills cannot silently drift.

**Open for business** means BTC Insights MCP is public and consumable via
**x402 paid MCP** (not product HTTP settle, Coinbase intake, or Bazaar).

## Free / OBO registry (customers)

| Field | Value |
|---|---|
| Canonical public registry | `https://mcp-gateway.rynocrypto.com` |
| BTC Insights registry path | `https://mcp-gateway.rynocrypto.com/registry/btc-insights/` |
| Customers | **Never Tailscale** — public Cloudflare only |

Operator-private Tailscale MagicDNS and loopback remain valid for local or
admin diagnostics. They are not the customer front door.

## Paid MCP via x402

| Field | Value |
|---|---|
| Canonical public hostname | `https://x402.rynocrypto.com` |
| Production Worker | `terrahash-x402-gateway-production` |
| Operator URL | `*.workers.dev` for that Worker still works; prefer the brand host for customers |
| Paid MCP path | `POST https://x402.rynocrypto.com/v1/paid/mcp/btc-insights` |
| Unpaid challenge | HTTP **402** + Exact payment required |
| Network | `eip155:8453` (Base mainnet) |
| Amount | `5000` atomic USDC (**$0.005**) **per `tools/call`** |
| Session | **None** — each `tools/call` requires its own payment |
| Free methods | `initialize`, `tools/list`, `ping` (answered by the gateway) |
| Paid methods | `tools/call` only |
| Public paid tools | Exactly **8** (gateway catalog names below) |
| Clients | Stock streamable-HTTP MCP (`Accept: application/json, text/event-stream`) |
| payTo | `0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6` |
| Agentic Market listing | <https://agentic.market/services/x402-rynocrypto-com> |

Do **not** advertise 38 tools as publicly callable on this path.

Product HTTP routes (for example `GET /v1/paid/insights/network-overview`) may
still use a different Exact amount. That is a **different path** (product HTTP
settle, not paid MCP) and is **not** the open-for-business definition for this
connector.

## Public paid tools (exactly 8)

Paid MCP `tools/list` and unpaid 402 bazaar enums expose these gateway catalog
names only:

1. `get_braiins_spot_orderbook`
2. `get_braiins_spot_trades`
3. `get_braiins_spot_bars`
4. `get_braiins_spot_stats`
5. `get_braiins_spot_settings`
6. `get_derivatives_orderbook`
7. `get_pool_hashrate`
8. `get_network_overview`

## Paid `tools/call` shape

Paid MCP verifies and canaries must send a real allowlisted MCP
`tools/call` with `params.name` set to one of the eight ids above. Never send
a bare `{"method":"tools/call"}` body.

Verified canary / paid-verify tool on this path:

- `get_network_overview`

Upstream gateway `allowedTools` / catalog wins on conflict. Free/OBO registry
may expose additional catalog ids that are **not** publicly payable on the
x402 path — do not advertise those as the paid public set.

## This client and payment

`autopilot-plugin` remains **detect-and-stop** on HTTP 402 (`payment_required`).
It does not settle, sign, or auto-pay. Wallet guidance lives in
[`x402-wallet.md`](./x402-wallet.md).

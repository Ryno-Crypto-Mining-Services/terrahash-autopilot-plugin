---
name: connect-btc-insights-mcp
description: >-
  Point a host MCP client at BTC Insights MCP using catalog tool ids. Use when
  connecting to hashprice, network, or related read tools. Do not claim A2A
  runtime support for BTC Insights.
---

# Connect BTC Insights MCP

An agent skill (Agent Skills `SKILL.md` convention). Guidance only — not an MCP
schema and not an A2A wire artifact.

## Purpose

Configure a host to call **BTC Insights** MCP tools. Capability facts live in
upstream `catalog.yaml` / the gateway paid allowlist; this plugin must not
invent tool ids.

## Upstream evidence

- Repository: `btc-insights-mcp-server`
- Evidence SHA: `b24e0a2704f697d7194785c14b3a5aa353228f7d`
- Protocol: MCP `2025-06-18`
- A2A: runtime **not implemented** (design card only) — never claim wire support

## Prerequisites

- Set `BTC_INSIGHTS_MCP_URL` (plugin variable / host config).
- **Customer path:** `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
  (mcp-gateway-registry OBO; see repository `docs/production-endpoints.md`).
- Server enforces policy in `execution.py` / `security/` — skills cannot bypass.
- Demo vs live data depends on upstream configuration; preserve provenance.

## Production public paths (verified)

Customers never Tailscale. Prefer Cloudflare public names:

- Free / OBO registry:
  `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
- Paid MCP via x402:
  `POST https://x402.rynocrypto.com/v1/paid/mcp/btc-insights`
  - Unpaid → HTTP **402** Exact on `eip155:8453`, amount **5000** ($0.005)
    **per `tools/call`** (no session), payTo
    `0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6`
  - `initialize`, `tools/list`, and `ping` are free; only `tools/call` is paid
  - Each paid call needs its own Exact payment (no session token)
  - Paid `tools/call` must include allowlisted `params.name` from the
    exactly-8 public set (for example `get_network_overview`) — never a bare
    `tools/call`
  - Do **not** advertise 38 tools as publicly callable on this path

Open for business = that paid MCP path (not product HTTP settle). Full table
and drift lock: repository `docs/production-endpoints.md` and
`docs/x402-paid-mcp-facts.md`.

Loopback and Tailscale MagicDNS remain operator/local patterns only.

## Catalog authority

**Public paid tools (exactly 8):**

- `get_braiins_spot_orderbook`, `get_braiins_spot_trades`,
  `get_braiins_spot_bars`, `get_braiins_spot_stats`,
  `get_braiins_spot_settings`
- `get_derivatives_orderbook`
- `get_pool_hashrate`
- `get_network_overview`

Free/OBO registry may expose additional catalog ids (for example
`get_current_hashprice`). Those are **not** the paid public set — do not
advertise them as payable on the x402 path.

Do not hand-edit generated upstream schemas or invent aliases without a mapping
table.

## Constraints

- Skills are guidance, not approval or entitlement.
- Do not document unpaid origin bypass.
- Do not invent unverified public FQDNs; use the verified names above or
  placeholders in `mcp.json`.
- GHCR image existence does not imply this plugin deploys or publishes it.
- `autopilot-plugin` stops on HTTP 402; it does not pay.
- Claude Desktop: use Custom Connectors for the registry HTTPS URL; do not put
  a raw `url` field in `claude_desktop_config.json` (stdio-only). Local stdio
  bridging uses pinned `mcp-remote@0.17.4` (see repository
  `fixtures/claude-desktop.mcp-remote.example.json`).

## Related skills

- `btc-hashprice-read` (free/OBO catalog tools when exposed)
- `btc-network-overview` (`get_network_overview` — also on the paid set)

## Related MCP artifacts

- Host config: this plugin's `mcp.json` and `.mcp.json` → server `btc-insights` → `${BTC_INSIGHTS_MCP_URL}`
- Upstream catalog: `src/btc_insights_mcp_server/catalog.yaml`
- Paid allowlist SoT: gateway `paid-routes.json` / `docs/x402-paid-mcp-facts.md`

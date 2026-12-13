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
upstream `catalog.yaml`; this plugin must not invent tool ids.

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
  - Unpaid → HTTP **402** Exact on `eip155:8453`, amount **10000** ($0.01)
    for a 1-hour session of 10 `tools/call` ($0.001 per call), payTo ending
    `CaC4`
  - `initialize`, `tools/list`, and `ping` are free; only `tools/call` is paid
  - After payment, send `X-TerraHash-Session-Token` from the Worker response
  - Paid `tools/call` must include allowlisted `params.name` (for example
    `get_network_hashrate`) — never a bare `tools/call`

Open for business = that paid MCP path (not product HTTP settle). Full table:
repository `docs/production-endpoints.md`.

Loopback and Tailscale MagicDNS remain operator/local patterns only.

## Catalog authority

Use catalog tool ids such as:

- `get_current_hashprice`, `get_hashprice`, `get_hashprice_volatility`
- `get_network_overview`, `get_network_hashrate`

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

- `btc-hashprice-read`
- `btc-network-overview`

## Related MCP artifacts

- Host config: this plugin's `mcp.json` → server `btc-insights` → `${BTC_INSIGHTS_MCP_URL}`
- Upstream catalog: `src/btc_insights_mcp_server/catalog.yaml`

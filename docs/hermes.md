# Hermes host connector notes

Hermes (`terrahash-operator` / hermes-agent) is an MCP-capable host. This plugin
does **not** vendor Hermes core or a payment plugin — it documents how to point
Hermes at TerraHash MCP surfaces safely.

Upstream Hermes MCP config lives in profile `config.yaml` under `mcp_servers`
([Hermes MCP guide](https://github.com/NousResearch/hermes-agent) tree:
`website/docs/user-guide/features/mcp.md`).

## Free / OBO path (customer)

Prefer mcp-gateway-registry HTTPS (customers never Tailscale):

```yaml
mcp_servers:
  btc-insights:
    url: "https://mcp-gateway.rynocrypto.com/registry/btc-insights/"
    # Auth: use Hermes remote MCP auth that matches Keycloak-in-registry
    # (typically auth: oauth). Do not paste live credentials into git.
```

Example fixture (placeholders only): `fixtures/hermes-mcp.example.yaml`.

After config:

1. Start a new Hermes session or `/reload-mcp` so tools register.
2. Call only catalog tool ids (`get_network_overview`, hashprice tools, …).
3. Preserve demo vs live provenance from tool results.

Skills in this repo (`connect-btc-insights-mcp`, `btc-network-overview`, …)
remain guidance for the agent; Hermes server-side policy still wins.

## Autopilot MCP / A2A

Autopilot registration artifacts remain `publishable: false`. Point Hermes at
loopback Autopilot MCP only for operator demos
(`http://127.0.0.1:18100/mcp`). Do not claim a public Autopilot registry listing
until Elvis approves one. A2A uses the separate Autopilot adapter and the
`connect-autopilot-a2a` skill — not BTC Insights.

## Paid path (Gate 2 / x402) — dependency

Hermes native MCP HTTP transport does **not** answer HTTP `402` /
`PAYMENT-SIGNATURE` by itself. A paid BTC Insights session sale goes through
the Cloudflare x402 Worker, then registry/backends — that is Gate 2 work
(Project Cloudflare PR #85 and related staging settle prompts).

| Layer | Free OBO | Paid session |
|---|---|---|
| Hermes MCP `url` → registry | Documented here | Not sufficient alone |
| Cloudflare x402 Worker settle | N/A | Required (Gate 2) |
| Payment helper (`@x402/fetch`, pay-cli, agent wallet skill, …) | N/A | Required — not this plugin |
| Official MCP Registry / CDP Bazaar listing | Separate Elvis OK | Bazaar needs successful settle |

**Do not** treat Worker URLs as the primary discovery path for ordinary MCP
tools. Customer discovery stays on `mcp-gateway.rynocrypto.com`. Paid settle
URLs are staging/operator Gate 2 procedures documented in the Project store
(e.g. `docs/hermes-x402-gate2-*-prompt.md`) — copy those prompts only with
Elvis OK lines; this plugin does not embed settle scripts.

Wire-compat notes that affect Hermes MCP clients against the paid Worker
(Streamable HTTP `Accept`, session headers, free-forward off) are Gate 2
engineering issues — not fixed by host-connector Markdown.

## What this repo will not ship for Hermes

- A Hermes core plugin or `pay` tool implementation
- Live BWS ids, buyer wallets, or Worker setting flips
- Production or staging deploys
- ChatGPT/Grok packaging (still docs-only elsewhere)

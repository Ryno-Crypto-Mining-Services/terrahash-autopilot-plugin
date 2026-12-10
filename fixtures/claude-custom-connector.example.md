# Claude Custom Connector — BTC Insights (example)

**Not a submit-ready marketplace asset.** Paste into Claude’s Custom Connector
UI only when connecting as an authorized customer/operator.

| Field | Value |
|---|---|
| Remote MCP URL | `https://mcp-gateway.rynocrypto.com/registry/btc-insights/` |
| Transport | Streamable HTTP (remote; Anthropic cloud egress) |
| Port | HTTPS 443 only |
| Sign-in | Follow what Claude detects against Keycloak-in-registry (OAuth / API key / none) |
| Autopilot MCP | Do not add a public Autopilot connector until listing is approved |

Steps: [`docs/hosts.md`](../docs/hosts.md) § Claude Desktop.  
Endpoint policy: [`docs/endpoints.md`](../docs/endpoints.md).

This connector URL is the free/OBO registry path. Paid MCP is the separate
x402 host in `docs/production-endpoints.md`. This plugin does not pay.

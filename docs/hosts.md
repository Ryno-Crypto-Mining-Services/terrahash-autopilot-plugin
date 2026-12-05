# Host support matrix

Honest host-connector support for Autopilot / BTC Insights. Prefer the **public
registry** customer path in [`endpoints.md`](./endpoints.md). Packaging beyond
Cursor is documented here; proprietary ChatGPT/Grok store packages are **not**
shipped in this repository.

| Host | Support level | Mechanism |
|---|---|---|
| **Cursor** | Primary | `.cursor-plugin/plugin.json` + `skills/` + `rules/` + `mcp.json` variables |
| **Claude Desktop / claude.ai** | First-class docs | Remote **Custom Connector** (HTTPS Streamable HTTP); local stdio via `mcp-remote` only |
| **Claude Code** | Secondary | Copy/submodule `skills/`; follow `AGENTS.md` / `CLAUDE.md` |
| **ChatGPT** | Docs-only | No TerraHash Actions/GPT package here; treat as remote MCP only if the host supports it |
| **Hermes** | Docs + skills | MCP client against registry URL; paid x402 is a separate Gate 2 helper |
| **OpenClaw** | Docs-only | Generic MCP HTTP client notes |
| **Grok / xAI** | Docs-only | Generic MCP client notes; no proprietary packaging verified |

Autopilot Nexus (LibreChat) web UI is **out of MVP** (founder Phase D deferred).

---

## Cursor

1. Install this Git repository as a Cursor plugin ([Cursor Plugins](https://cursor.com/docs/reference/plugins)).
2. Set plugin variables under **Plugins → Configure**:
   - `BTC_INSIGHTS_MCP_URL` → `https://mcp-gateway.rynocrypto.com/registry/btc-insights/` (customer)
   - `AUTOPILOT_MCP_URL` → operator-approved URL (loopback until Autopilot is publicly listed)
3. Use skills for tool ids and provenance; they are guidance, not authorization.

Root `mcp.json` expands the same `${…}` placeholders. Example filled values:
`fixtures/mcp.example.json`.

Marketplace submit (Cursor directory) remains deferred until Elvis OK.

---

## Claude Desktop / claude.ai (Custom Connectors)

Claude connects to **remote** MCP servers from Anthropic cloud infrastructure
over public HTTPS on port **443**. Private Tailscale / loopback URLs will not
work as Custom Connectors.

### Customer path — BTC Insights via registry

1. Open **Customize → Connectors** (Pro/Max) or org **Connectors** (Team/Enterprise).
2. **Add custom connector** → paste:  
   `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
3. Confirm the sign-in method Claude detects (OAuth / API key / none) against
   Keycloak-in-registry expectations. Do not paste secrets into this repo.
4. Enable the connector per conversation via **+ → Connectors**.

Official Anthropic guidance:
[Custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

### Do not put Streamable HTTP `url` in `claude_desktop_config.json`

`claude_desktop_config.json` is **stdio-only** (`command` required). A `"url"`
field is not a supported remote MCP entry and can cause the desktop app to
strip `mcpServers` on load. For remote HTTPS, use **Custom Connectors**, not
the local JSON file.

### Local loopback (developer) — stdio bridge

For a **local** HTTP MCP on the machine, bridge with `mcp-remote` as a stdio
command. Example fixture: `fixtures/claude-desktop.mcp-remote.example.json`.

```json
{
  "mcpServers": {
    "btc-insights-local": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://127.0.0.1:18000/mcp",
        "--transport",
        "http-only"
      ]
    }
  }
}
```

That path is for operators developing against loopback. Customers use the
registry Custom Connector URL above.

### Autopilot MCP on Claude

Do **not** publish an Autopilot Custom Connector URL until a public registry
listing is approved. Registration artifacts remain `publishable: false`.

---

## Claude Code

Copy or submodule the `skills/` tree into a project Claude Code can load.
Keep `AGENTS.md` as the policy pointer. Dual Agent Plugins root `plugin.json`
is deferred (Cursor-first). Point any MCP config at the same registry URL for
BTC Insights.

---

## ChatGPT

**Honest gap:** this repo does not ship a ChatGPT GPT Actions schema, Store
listing, or OpenAI-proprietary connector package. Cursor’s plugin shape is
**not** portable to ChatGPT.

If / when the ChatGPT product surface accepts a remote Streamable HTTP MCP URL
with OAuth comparable to Claude Custom Connectors, use the same BTC Insights
registry URL from [`endpoints.md`](./endpoints.md). Until that packaging is
verified in-product, treat ChatGPT as **docs-only** — do not invent an Actions
OpenAPI wrapper here.

Paid ChatGPT monetization is unrelated to Cursor marketplace and still depends
on Gate 2 x402 for TerraHash’s paid MCP path.

---

## Hermes

Hermes is an MCP-capable operator/agent host in the TerraHash stack.

1. Configure the MCP HTTP endpoint to the BTC Insights registry URL (customer)
   or loopback (debug).
2. Follow skills for tool ids (`get_network_overview`, hashprice tools, etc.).
3. **Paid** settle (x402 → registry → tools/call) is **not** native Hermes MCP
   signing today — Gate 2 Cloudflare paid-MCP work + a payment helper are
   required. Free OBO `initialize` / `tools/list` does not wait on Gate 2.

Do not use Tailscale MagicDNS as the Hermes customer path.

---

## OpenClaw

Docs-only. Point any generic MCP Streamable HTTP client at the registry BTC
Insights URL. No OpenClaw-specific package is maintained in this repository.

---

## Grok / xAI

Docs-only. No proprietary Grok/xAI connector package has been verified. If the
host can attach a remote MCP HTTPS endpoint, use the same registry URL.
Otherwise treat as out of packaging scope until evidence exists.

---

## A2A clients

Autopilot A2A listens separately (local default `:18101`). Use the
`connect-autopilot-a2a` skill. Do **not** treat BTC Insights as an A2A agent —
upstream documents design cards only; runtime is not implemented. Public A2A
cards remain gated (`publishable: false`).

---

## Marketplace directories (not host plugins)

Listing on Official MCP Registry, Glama, Docker MCP Catalog, or CDP x402 Bazaar
is **operator work** covered by Project `docs/marketplaces/` runbooks — not
performed by installing this plugin. CDP Bazaar indexing requires a successful
paid settle (Gate 2 dependency).

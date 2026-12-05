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
| **ChatGPT** | Docs-only research | Manual Custom MCP URL possible; no Agent Plugins / Actions package shipped — [`chatgpt.md`](./chatgpt.md) |
| **Hermes** | Docs + skills | MCP client against registry URL; paid x402 is a separate Gate 2 helper — [`hermes.md`](./hermes.md) |
| **OpenClaw** | Docs-only stub | `mcp.servers` Streamable HTTP to registry — [`openclaw.md`](./openclaw.md) |
| **Grok / xAI** | Docs-only stub | Custom MCP connector URL — [`grok.md`](./grok.md) |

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
        "mcp-remote@0.17.4",
        "http://127.0.0.1:18000/mcp",
        "--transport",
        "http-only"
      ]
    }
  }
}
```

Pin `mcp-remote` to a reviewed version (fixture uses `0.17.4`); do not use an
unpinned `mcp-remote` / `@latest` in copyable configs.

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

Docs-only packaging research: OpenAI supports **Add custom MCP server** (public
HTTPS Streamable HTTP/SSE) and a separate **Agent Plugins** package shape that
is not Cursor’s `.cursor-plugin/`. This repo does **not** invent or submit a
ChatGPT/Codex plugin package (dual Agent Plugins manifest remains deferred).

Operators may manually point ChatGPT at the BTC Insights registry URL. Full
notes and non-goals: [`chatgpt.md`](./chatgpt.md).

---

## Hermes

Hermes is an MCP-capable operator/agent host. Configure `mcp_servers` in the
Hermes profile `config.yaml` with the BTC Insights registry URL (customer) or
Autopilot loopback (operator). Full notes, YAML example, and **Gate 2 paid-path
dependency** (native MCP does not sign x402): [`hermes.md`](./hermes.md).

Fixture: `fixtures/hermes-mcp.example.yaml`. Do not use Tailscale as the
customer path. ChatGPT/Grok packaging remains docs-only (see sections below).

---

## OpenClaw

Docs-only stub: configure `mcp.servers` with Streamable HTTP to the registry.
No OpenClaw package is maintained here. Details: [`openclaw.md`](./openclaw.md).

---

## Grok / xAI

Docs-only stub: Grok Custom MCP / Bring Your Own MCP accepts a public HTTPS
URL — use the BTC Insights registry path. No Grok store package here. Details:
[`grok.md`](./grok.md).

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

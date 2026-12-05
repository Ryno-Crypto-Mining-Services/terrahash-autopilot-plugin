# terrahash-autopilot-plugin

Cursor Plugin and portable Agent Skills for connecting host agents to the
**TerraHash Autopilot** multi-agent suite and **BTC Insights** MCP services.

This repository is a **host connector** package: Markdown skills, a thin Cursor
rule, `mcp.json` with URL variables, and host docs/fixtures (Claude Desktop
Custom Connectors, Cursor plugin). It does **not** ship an MCP or A2A server,
container image, Helm chart, or marketplace listing submission.

## What you get

| Surface | Purpose |
|---|---|
| `.cursor-plugin/plugin.json` | Cursor Plugin manifest (`terrahash-autopilot`) + URL variables |
| `skills/*/SKILL.md` | How to configure and call verified Autopilot / BTC Insights tools |
| `mcp.json` | `${AUTOPILOT_MCP_URL}` / `${BTC_INSIGHTS_MCP_URL}` |
| `docs/` | Host matrix, endpoints, security/provenance, protocol pin mirror |
| `fixtures/` | Cursor MCP JSON, Claude Desktop bridge/connector notes, Hermes `mcp_servers` YAML |
| `scripts/validate_*.py` | Structure, JSON, and pin consistency gates |

## What this is not

- Not a second Autopilot or BTC Insights runtime (`src/` lives upstream).
- Not a Cursor / Claude marketplace publication (deferred; needs Elvis OK).
- Not BTC Insights A2A wire support (upstream A2A runtime is not implemented).
- Not a ChatGPT Actions/GPT package or Grok store package (docs-only gaps).
- Not Gate 2 paid x402 settle — free OBO connector docs proceed independently.

## Customer endpoint (BTC Insights)

Preferred host URL (mcp-gateway-registry OBO):

`https://mcp-gateway.rynocrypto.com/registry/btc-insights/`

Details: [`docs/endpoints.md`](docs/endpoints.md). Customers never Tailscale.

## Install (Cursor, from Git)

1. Install this public Git repository as a Cursor plugin (see
   [Cursor Plugins](https://cursor.com/docs/reference/plugins)).
2. Configure plugin variables under **Plugins → Configure**:
   - `BTC_INSIGHTS_MCP_URL` — registry URL above
   - `AUTOPILOT_MCP_URL` — e.g. `http://127.0.0.1:18100/mcp` until Autopilot is publicly listed
3. Use the skills; they are guidance for hosts, not authorization.

Example filled config: `fixtures/mcp.example.json`.

## Claude Desktop / claude.ai

Use **Custom Connectors** with the BTC Insights registry HTTPS URL. Do **not**
put a Streamable HTTP `url` in `claude_desktop_config.json` (stdio-only). Local
loopback bridging example: `fixtures/claude-desktop.mcp-remote.example.json`.

See [`docs/hosts.md`](docs/hosts.md).

## Skills (MVP)

| Skill | Upstream surface |
|---|---|
| `connect-autopilot-mcp` | Autopilot MCP adapter |
| `estimate-mining-profitability` | Tool `estimate_mining_profitability` |
| `connect-autopilot-a2a` | Autopilot A2A 0.3.0 (`message/send`, `tasks/get`) |
| `connect-btc-insights-mcp` | BTC Insights MCP (catalog authority + registry path) |
| `btc-hashprice-read` | `get_current_hashprice` / `get_hashprice` |
| `btc-network-overview` | `get_network_overview` |

## Protocol pins

Mirrored from Autopilot `protocol-lock/pins.yaml` @
`5d5fb3e952bbe2df50ea2453f9bb309f17796d72`:

- MCP `2025-06-18`
- A2A `0.3.0`
- Autopilot registration artifacts: `publishable: false`

BTC Insights evidence SHA: `b24e0a2704f697d7194785c14b3a5aa353228f7d`.

Details: [`docs/protocol-pins.md`](docs/protocol-pins.md).

## Hosts

See [`docs/hosts.md`](docs/hosts.md). Detail pages: Hermes
[`docs/hermes.md`](docs/hermes.md), ChatGPT research
[`docs/chatgpt.md`](docs/chatgpt.md), Grok [`docs/grok.md`](docs/grok.md),
OpenClaw [`docs/openclaw.md`](docs/openclaw.md).

## Validate locally

```bash
python3 --version   # >= 3.12
python3 scripts/validate_skills.py
python3 scripts/validate_mcp_json.py
python3 scripts/validate_pins.py
```

## License

Apache License 2.0 — see [`LICENSE`](LICENSE).

## Security

See [`SECURITY.md`](SECURITY.md) and
[`docs/security-and-provenance.md`](docs/security-and-provenance.md).

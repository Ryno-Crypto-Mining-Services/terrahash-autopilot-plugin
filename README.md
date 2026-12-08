# terrahash-autopilot-plugin

Cursor Plugin, portable Agent Skills, and the official direct MCP client for
connecting host agents to the **TerraHash Autopilot** multi-agent suite and
**BTC Insights** MCP services.

The client is `autopilot-plugin` (`autopilot-client-core`), copied from
`terrahash-autopilot` `packages/client-core` at
`66c477fc3721ddf0b79f5dcd0c412b524cf51f7e`. It negotiates MCP `2025-06-18`
only. This repository does **not** ship an MCP or A2A server, container image,
Helm chart, or a listing on cursor.com/marketplace.

## What you get

| Surface | Purpose |
|---|---|
| `.cursor-plugin/marketplace.json` | Plugin store index. Lists `terrahash-autopilot`. |
| `plugins/terrahash-autopilot/` | The plugin the store points at: skills, rule, `mcp.json` placeholders, and the Python client |
| `plugins/terrahash-autopilot/.cursor-plugin/plugin.json` | Cursor Plugin manifest + URL variables |
| `docs/` | Host matrix, security/provenance, protocol pin mirror |
| `scripts/validate_*.py` | Structure, JSON, pin, and store-index gates |

## What this is not

- Not a second Autopilot or BTC Insights server. Gateway, billing, and admin code stay upstream.
- Not public product DNS or registry enablement.
- Not a cursor.com/marketplace submission (the store index below is this repository).
- Not BTC Insights A2A wire support (upstream A2A runtime is not implemented).

## Install the client

```sh
python3 -m pip install "git+https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin.git#subdirectory=plugins/terrahash-autopilot"
autopilot-plugin --help
```

From a clone of this repository:

```sh
python3 -m pip install "./plugins/terrahash-autopilot"
```

`autopilot-plugin init` writes `autopilot-plugin.yaml` with environment variable
names, not secret values. Tokens are not written to logs. See
[`plugins/terrahash-autopilot/README.md`](plugins/terrahash-autopilot/README.md).

## Browse and install from the plugin store

The store index is [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json).
It has one entry: `terrahash-autopilot`, source directory
`plugins/terrahash-autopilot` (`metadata.pluginRoot` is `plugins`).

1. In Cursor, open **Dashboard → Plugins & MCPs → Team marketplaces → Import from a repository**.
2. Paste `https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin`.
3. Install **terrahash-autopilot** from **Customize**.

Without a team marketplace, copy `plugins/terrahash-autopilot` to
`~/.cursor/plugins/local/terrahash-autopilot` and reload Cursor.

Then set plugin variables under **Plugins → Configure**:

- `AUTOPILOT_MCP_URL` — e.g. `http://127.0.0.1:18100/mcp` for local Autopilot MCP
- `BTC_INSIGHTS_MCP_URL` — operator-approved BTC Insights MCP URL

Skills are guidance for hosts, not authorization. `mcp.json` holds URL
placeholders only and does not negotiate MCP. The supported client is
`autopilot-plugin`.

Example filled config (loopback / patterns only):
`plugins/terrahash-autopilot/fixtures/mcp.example.json`.

Tailscale operators may use MagicDNS **patterns** such as
`http://terrahash-autopilot-mcp.<tailnet>:18100/mcp`. This README does not claim
a live host or public Cloudflare FQDN.

## Skills (MVP)

| Skill | Upstream surface |
|---|---|
| `connect-autopilot-mcp` | Autopilot MCP adapter |
| `estimate-mining-profitability` | Tool `estimate_mining_profitability` |
| `connect-autopilot-a2a` | Autopilot A2A 0.3.0 (`message/send`, `tasks/get`) |
| `connect-btc-insights-mcp` | BTC Insights MCP (catalog authority) |
| `btc-hashprice-read` | `get_current_hashprice` / `get_hashprice` |
| `btc-network-overview` | `get_network_overview` |

## Protocol pins

Mirrored from Autopilot `protocol-lock/pins.yaml` @
`5d5fb3e952bbe2df50ea2453f9bb309f17796d72`:

- MCP `2025-06-18`
- A2A `0.3.0`
- `publishable: false`

BTC Insights evidence SHA: `b24e0a2704f697d7194785c14b3a5aa353228f7d`.

Details: [`docs/protocol-pins.md`](docs/protocol-pins.md).

## Hosts

See [`docs/hosts.md`](docs/hosts.md) for Cursor (primary), Claude Code (skills
clone), and docs-only notes for ChatGPT / Hermes / OpenClaw / Grok.

## Validate locally

```bash
python3 --version   # >= 3.12
python3 scripts/validate_skills.py
python3 scripts/validate_mcp_json.py
python3 scripts/validate_pins.py
python3 scripts/validate_store.py
```

## License

Apache License 2.0 — see [`LICENSE`](LICENSE).

## Security

See [`SECURITY.md`](SECURITY.md) and
[`docs/security-and-provenance.md`](docs/security-and-provenance.md).

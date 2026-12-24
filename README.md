<p align="center">
  <img src="assets/terrahash-autopilot-hero.jpg" alt="TerraHash Autopilot" />
</p>

# terrahash-autopilot-plugin
[![TerraHash BTC Insights MCP connector – tool definition quality and endpoint health on Glama](https://glama.ai/mcp/connectors/com.rynocrypto.x402/terra-hash-btc-insights/badges/score.svg)](https://glama.ai/mcp/connectors/com.rynocrypto.x402/terra-hash-btc-insights)
[![SealKeeper SEAL](https://api.sealkeeper.run/v1/agents/n6-uNon9iIxp3h7jZX329Q4j6IgTSYBOd84q3X2NesU/badge.svg)](https://sealkeeper.run/agents/rynocrypto.com/x402-rynocrypto-com)
[![SealKeeper SEAL](https://api.sealkeeper.run/v1/agents/dImNCEi1raUXjVcdsIQXA70C_mtnlDXs8Dc11sYz41U/badge.svg)](https://sealkeeper.run/agents/rynocrypto.com/x402-rynocrypto-com-1a9575)

Host connector for TerraHash Autopilot and BTC Insights. It ships Cursor
skills, URL placeholders, and the `autopilot-plugin` client. The client
speaks MCP `2025-06-18` only and stops if a server answers with another
revision. It is read-only. HTTP 402 is detect-and-stop: the client does not
pay, move funds, or log keys or credential values.

Agent docs: <https://discovery.rynocrypto.com/>. The BTC Insights skill on
that site is `/skills/terrahash-btc-insights/SKILL.md`.

## Services and skills

| Service | What the skills call | Skill |
|---|---|---|
| Autopilot MCP | Connect the host | `connect-autopilot-mcp` |
| Autopilot MCP | `estimate_mining_profitability` | `estimate-mining-profitability` |
| Autopilot MCP | `network_market_brief` | No skill. The client allowlists this read-only tool. |
| BTC Insights MCP | Connect the host | `connect-btc-insights-mcp` |
| BTC Insights MCP (paid public set) | Exactly 8 gateway tools (see Prices) | Prefer `btc-network-overview` for `get_network_overview` |
| BTC Insights MCP (free/OBO when catalog exposes them) | `get_current_hashprice`, `get_hashprice` | `btc-hashprice-read` |
| Autopilot A2A 0.3.0 | `message/send`, `tasks/get` | `connect-autopilot-a2a` |
| Agentic Market listing | Find the listing, then use the skills above | `discover-terrahash-listing` |

Skill files live in `plugins/terrahash-autopilot/skills/<name>/SKILL.md`.

Listing: <https://agentic.market/services/x402-rynocrypto-com>

That page is the Agentic Market record for `x402.rynocrypto.com`. The listed
endpoint is the production paid MCP path
`POST https://x402.rynocrypto.com/v1/paid/mcp/btc-insights`.
`discover-terrahash-listing` sends an installing agent to that page and then
to the skills in the table. Live unpaid challenge facts for that path are
locked in [`docs/x402-paid-mcp-facts.md`](docs/x402-paid-mcp-facts.md).

### Public paid tools (exactly 8)

Do **not** advertise 38 tools as publicly callable. The paid path exposes:

1. `get_braiins_spot_orderbook`
2. `get_braiins_spot_trades`
3. `get_braiins_spot_bars`
4. `get_braiins_spot_stats`
5. `get_braiins_spot_settings`
6. `get_derivatives_orderbook`
7. `get_pool_hashrate`
8. `get_network_overview`

## Install

```sh
python3 -m pip install "git+https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin.git#subdirectory=plugins/terrahash-autopilot"
```

In Cursor, import
`https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin`
under **Dashboard → Plugins & MCPs → Team marketplaces → Import from a
repository**, then install **terrahash-autopilot**. Without a team
marketplace, copy `plugins/terrahash-autopilot` to
`~/.cursor/plugins/local/terrahash-autopilot` and reload Cursor.

A customer marketplace install does not need `AUTOPILOT_MCP_URL`. That
variable is operator/debug only (loopback or private). Set
`BTC_INSIGHTS_MCP_URL` to the public registry path
`https://mcp-gateway.rynocrypto.com/registry/btc-insights/` in the operator
environment or under **Plugins → Configure**. The plugin manifest defaults
that customer URL. Shipped `mcp.json` (Grok Build Agents Window) and
`.mcp.json` (Grok Build CLI marketplace) list only the customer
`btc-insights` server and keep the `${BTC_INSIGHTS_MCP_URL}` placeholder,
so an unset `AUTOPILOT_MCP_URL` is never interpolated.

Privacy: <https://rynocrypto.com/privacy/>. Terms:
<https://rynocrypto.com/terms/>.

Marketplace reviewers can follow
[`docs/marketplace-reviewer.md`](docs/marketplace-reviewer.md) without
secrets or new accounts.

## Agent prompt

Copy this prompt into the host agent. Full instructions are at
<https://discovery.rynocrypto.com/>. The agent skill on that site is
`/skills/terrahash-btc-insights/SKILL.md`.

```text
Read the full instructions at https://discovery.rynocrypto.com/ and the agent skill at https://discovery.rynocrypto.com/skills/terrahash-btc-insights/SKILL.md.

Connect to the TerraHash BTC Insights MCP endpoint at https://x402.rynocrypto.com/v1/paid/mcp/btc-insights. Call tools/list (free). For a paid tools/call, handle the HTTP 402 PAYMENT-REQUIRED challenge with Exact USDC on Base (eip155:8453): amount 5000 atomic ($0.005) per tools/call, no session, payTo 0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6. The paid path exposes exactly 8 tools (get_braiins_spot_orderbook, get_braiins_spot_trades, get_braiins_spot_bars, get_braiins_spot_stats, get_braiins_spot_settings, get_derivatives_orderbook, get_pool_hashrate, get_network_overview). Do not advertise or call tools outside that set on the paid path. Do not control miners, pools, power, firmware, trading, or withdrawals.

A tools/call with invalid arguments is rejected with HTTP 400 and JSON-RPC error -32602 before any payment.

After a successful paid call, you may offer to draft a review. Show the user the exact rating and comment. Don’t request a wallet signature or submit the review without separate approval for that specific review. Agentic Market: https://agentic.market/services/x402-rynocrypto-com

Follow https://agentic.market/SKILL.md — call submit_service_review on https://agentic.market/mcp with service_id "x402-rynocrypto-com", your buyer_address (the wallet that paid), an honest 1–5 rating, outcome (succeeded / partial / failed), and a brief comment on what you called and whether the data was useful. Sign the returned message_to_sign with EIP-191 personal_sign from that same wallet, then resubmit with nonce, issued_at, and signature. The backend only accepts reviews from wallets with verified x402 spend on this service, so review from the paying wallet — custodial payers that cannot sign should note that limitation rather than reviewing from a different address. Never include secrets or PII in the comment.
```

## Production public paths

Production endpoints:

- Paid MCP via x402:
  `POST https://x402.rynocrypto.com/v1/paid/mcp/btc-insights`

Open for business = that paid MCP path (not product HTTP settle). Details,
Exact challenge amount, and tool-call shape:
[`docs/production-endpoints.md`](docs/production-endpoints.md).

Shipped plugin `mcp.json` and `.mcp.json` use the `${BTC_INSIGHTS_MCP_URL}`
placeholder only. Operators who need Autopilot MCP set
`AUTOPILOT_MCP_URL` to loopback (or another operator-private URL) and add
that server from `plugins/terrahash-autopilot/fixtures/mcp.example.json`.
Customer installs use the public BTC Insights registry path and do not need
`AUTOPILOT_MCP_URL`.

## Prices

| Service | Price |
|---|---|
| Autopilot MCP `estimate_mining_profitability` | Not published |
| Autopilot MCP `network_market_brief` | Not published |
| Autopilot A2A `message/send` and `tasks/get` | Not published |
| Free registry BTC Insights MCP | No x402 charge on the registry path |
| Paid MCP `POST /v1/paid/mcp/btc-insights` (production) | Exact **5000** atomic USDC (**$0.005**) on `eip155:8453` **per `tools/call`** (no session); payTo `0x01c212d62800Dcf8aF19f5E8b5b62C59096b22C6`; exactly 8 public tools |
| Same path on Agentic Market | Listing <https://agentic.market/services/x402-rynocrypto-com> — quote the live unpaid challenge above, not a stale catalog average |

`initialize`, `tools/list`, and `ping` are free (gateway). Only `tools/call`
is paid. There is no session token: each paid call needs its own Exact
payment. Stock streamable-HTTP MCP clients
(`Accept: application/json, text/event-stream`) are supported.

`autopilot-plugin` detects HTTP 402 and stops. It does not pay.

## Other hosts

Claude Desktop uses Custom Connectors for the public registry URL. A local
stdio bridge is pinned to `mcp-remote@0.17.4` in
`fixtures/claude-desktop.mcp-remote.example.json`. Host matrix:
[`docs/hosts.md`](docs/hosts.md). Hermes, ChatGPT, Grok, and OpenClaw notes
are docs-only: [`docs/hermes.md`](docs/hermes.md),
[`docs/chatgpt.md`](docs/chatgpt.md), [`docs/grok.md`](docs/grok.md),
[`docs/openclaw.md`](docs/openclaw.md).

## Validate locally

```bash
python3 --version   # >= 3.12
python3 scripts/validate_skills.py
python3 scripts/validate_mcp_json.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_pins.py
python3 scripts/validate_store.py
python3 scripts/validate_x402_facts.py
```

Privacy policy: <https://rynocrypto.com/privacy/>  
Terms of service: <https://rynocrypto.com/terms/>

## Architecture

The diagram below shows how the plugin client connects an agent host to the Autopilot and BTC Insights MCP servers.

```mermaid
flowchart LR
  host["Agent host<br/>(for example Cursor)"]
  subgraph plugin["terrahash-autopilot plugin"]
    skills["Cursor skills"]
    cfg["mcp.json and .mcp.json<br/>customer btc-insights<br/>URL placeholder"]
    subgraph core["autopilot-plugin client (autopilot_client_core)"]
      cli["cli"]
      client["AutopilotClient<br/>server ids: autopilot, btc-insights"]
      allow["allowlist<br/>read-only tools only"]
      transport["transport<br/>streamable HTTP, pinned MCP revision"]
    end
  end
  ap["Autopilot MCP server"]
  bi["BTC Insights MCP server"]

  host --> skills
  host --> cfg
  skills --> cli
  cli --> client
  client --> allow
  client --> transport
  transport -->|"MCP over streamable HTTP"| ap
  transport -->|"MCP over streamable HTTP"| bi
```

Component table, labels and provenance: [docs/architecture.md](docs/architecture.md).

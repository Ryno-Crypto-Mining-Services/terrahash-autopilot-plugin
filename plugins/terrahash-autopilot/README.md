# autopilot-client-core

Cursor plugin `terrahash-autopilot` and the `autopilot-plugin` command. This directory is the store entry indexed by the repository root `.cursor-plugin/marketplace.json`.

The Python client is a copy of `terrahash-autopilot` `packages/client-core` at `66c477fc3721ddf0b79f5dcd0c412b524cf51f7e`. It does not include gateway, billing, admin, or secret-bearing code. Use is under this repository's Apache-2.0 `LICENSE`.

Direct MCP client for two servers:

- Autopilot MCP (no client token; the URL must be loopback until a per-request credential exists)
- BTC Insights MCP (HTTP requires a bearer token)

The client negotiates MCP `2025-06-18` and fails closed on any other revision. It does not call mcp-gateway-registry, ANS, Nexus, or A2A, and it does not spawn stdio processes.

## Install

From a clone of this repository:

```sh
python3 -m pip install "./plugins/terrahash-autopilot"
autopilot-plugin --help
```

From the public Git repository, without the private Autopilot monorepo:

```sh
python3 -m pip install "git+https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin.git#subdirectory=plugins/terrahash-autopilot"
```

## Configure

`autopilot-plugin init` writes `autopilot-plugin.yaml`. The file stores environment variable names, not secret values.

A customer marketplace install does not need `AUTOPILOT_MCP_URL`. Autopilot
MCP stays operator/debug only. For the public BTC Insights registry path:

```sh
export AUTOPILOT_TENANT_ID=local
export BTC_INSIGHTS_MCP_URL=https://mcp-gateway.rynocrypto.com/registry/btc-insights/
```

Operators running loopback demos can also set:

```sh
export AUTOPILOT_TENANT_ID=local
export AUTOPILOT_MCP_URL=http://127.0.0.1:18100/mcp
export BTC_INSIGHTS_MCP_URL=http://127.0.0.1:18000/mcp
export BTC_INSIGHTS_MCP_TOKEN=   # bearer the BTC Insights server will accept
autopilot-plugin doctor
autopilot-plugin list-services
autopilot-plugin call btc-insights.get_current_hashprice --arg currency=USD --arg hashunit=PHS
```

Host MCP files: `mcp.json` (Grok Build Agents Window) and `.mcp.json`
(Grok Build CLI marketplace) list only `btc-insights` and keep the
`${BTC_INSIGHTS_MCP_URL}` placeholder. Operator Autopilot loopback stays
in `fixtures/mcp.example.json`.

Privacy: <https://rynocrypto.com/privacy/>. Terms:
<https://rynocrypto.com/terms/>.

`init --mcp-json servers.json` writes host `mcpServers` entries with URL placeholders only. It does not write an Authorization header. Hosts must not attach `BTC_INSIGHTS_MCP_TOKEN`. That file must be a different path from the config. The same path is refused before either file is written. That file does not negotiate a protocol revision. The supported client is `autopilot-plugin`.

`X-Autopilot-Tenant-Id` is sent for traceability. Autopilot MCP does not treat it as authority. An Autopilot URL must be loopback (`127.0.0.1`, `::1`, or `localhost`) until a real per-request credential exists. The discovery cache is keyed by tenant id and endpoint URL, stores tool metadata only, and returns a copy of that metadata.

## Security

Advertised tools are untrusted. A tool is exposed only when its name is on the copied allowlist, `readOnlyHint` is true, and `destructiveHint` is false. Names for miner, pool, cooling, power, firmware, payment, transfer, trade, treasury, or shell actions are blocked. Descriptions and results are data. A tool result over 100000 bytes, or nested more than 32 levels, is `schema_mismatch` and is not copied.

Arguments are checked against the advertised JSON Schema before `tools/call`. HTTP 402 becomes `payment_required` and stops. The client does not sign or pay. A JWT whose `exp` is past is `expired_token` and is not sent. HTTP 401 is `invalid_token`. A bearer token is sent only to `https`, or to loopback `http` (`127.0.0.1`, `::1`, `localhost`). Any other `http` URL is refused before a connection. A URL with userinfo is refused before a connection, including one supplied on a runtime object rather than in the config file. Tokens are not written to logs or error messages.

Retries run only after a timeout, at most two extra attempts, and only when the server marked the tool read-only and idempotent.

## Troubleshooting

| Code | Meaning |
|---|---|
| `config` | The config file or a required environment variable is missing or unusable. |
| `protocol_mismatch` | The server answered with a revision other than `2025-06-18`. |
| `expired_token` | The bearer JWT `exp` is not in the future, or the server said the token is expired. |
| `invalid_token` | The bearer is missing or the server rejected it. |
| `timeout` | The call exceeded `timeout_seconds`. |
| `payment_required` | The server returned HTTP 402. No payment was attempted. |
| `schema_mismatch` | Arguments or a pinned tool schema did not match. |
| `unknown_tool` | The server did not advertise that tool. |
| `tool_not_allowed` | The tool was advertised and rejected by the allowlist or the read-only check. |

`doctor` opens a session on each server. A warm discovery cache is not treated as connectivity. It reports connectivity, the configured auth mode, the negotiated revision, and whether allowlisted tools still match the pinned contract. Demo BTC Insights results and Autopilot evidence whose source version starts with `demo:` are labeled `data_mode: fixture`. That is not a live upstream. A missing freshness field is `unknown`, including evidence that does not carry one.

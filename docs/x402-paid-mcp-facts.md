# Paid MCP facts (plugin SoT)

Canonical values this plugin may advertise for production paid BTC Insights
MCP via x402. `scripts/validate_x402_facts.py` fails CI when README, skills,
boundaries, fixtures, or `docs/production-endpoints.md` drift from these
strings or reintroduce stale session / $0.01 / 38-tool wording.

| Field | Value |
|---|---|
| Paid MCP URL | `https://x402.rynocrypto.com/v1/paid/mcp/btc-insights` |
| Network | `eip155:8453` (Base mainnet) |
| Amount (atomic USDC) | `5000` |
| Amount (USD) | `$0.005` |
| Billing | **Per `tools/call`** — no session grant; each call needs its own payment |
| payTo | `0x52d046b281e630aA20f89E7e82d9B1F5cBc0CaC4` |
| Public paid tools | Exactly **8** (gateway catalog names below) |
| Agentic Market listing | <https://agentic.market/services/x402-rynocrypto-com> |

## Public paid tool names (exactly 8)

1. `get_braiins_spot_orderbook`
2. `get_braiins_spot_trades`
3. `get_braiins_spot_bars`
4. `get_braiins_spot_stats`
5. `get_braiins_spot_settings`
6. `get_derivatives_orderbook`
7. `get_pool_hashrate`
8. `get_network_overview`

Do **not** advertise 38 tools as publicly callable on this path.
`initialize` / `tools/list` / `ping` are free; only `tools/call` is paid.

Live unpaid challenges and the gateway allowlist are the external authority.
If they disagree with this file, update this file and the validator together —
do not paper over drift in skills or the README alone.

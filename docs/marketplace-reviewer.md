# Marketplace reviewer test instructions (draft)

This is a draft path a marketplace reviewer can follow against the public
plugin repository. Technical Writer may revise the wording later. No secrets,
accounts, or credentials are created by this document.

This plugin is read-only and advisory. It does not pay, move funds, or
control miners, pools, firmware, or power.

## What you need

- The public repository
  `https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin`
- Python 3.12 or newer
- Network access to `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
- No wallet, API key, or operator Tailscale access

Plugin package directory: `plugins/terrahash-autopilot/`

Customer BTC Insights URL:

`https://mcp-gateway.rynocrypto.com/registry/btc-insights/`

`AUTOPILOT_MCP_URL` is operator/debug only. Leave it unset for this review.

## 1. Clone and inspect

```sh
git clone https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin.git
cd terrahash-autopilot-plugin
```

Confirm:

- `plugins/terrahash-autopilot/.cursor-plugin/plugin.json` exists
- `logo` is `assets/terrahash-autopilot-logo.png`
- `plugins/terrahash-autopilot/mcp.json` exists (Grok Build Agents Window)
- `plugins/terrahash-autopilot/.mcp.json` exists (Grok Build CLI marketplace)
- both MCP files use `${BTC_INSIGHTS_MCP_URL}` / `${AUTOPILOT_MCP_URL}`
  placeholders only
- `plugin.json` `variables.required` does not include `AUTOPILOT_MCP_URL`
- `plugin.json` does not mention the paid x402 host
- root `README.md` and `plugins/terrahash-autopilot/README.md` link
  https://rynocrypto.com/privacy/ and https://rynocrypto.com/terms/

## 2. Install the plugin locally

Grok Build Agents Window / Cursor-style local plugin:

```sh
mkdir -p ~/.cursor/plugins/local
cp -R plugins/terrahash-autopilot ~/.cursor/plugins/local/terrahash-autopilot
```

Reload the host, then open the plugin list and confirm `terrahash-autopilot`
is present with its skills.

Grok Build CLI / TUI: load the same plugin directory so `.mcp.json` is
visible. Do not submit a marketplace listing as part of this review.

Optional client install from the public repo:

```sh
python3 -m pip install "./plugins/terrahash-autopilot"
autopilot-plugin --help
```

## 3. Configure without secrets

Set only the customer registry URL:

```sh
export BTC_INSIGHTS_MCP_URL=https://mcp-gateway.rynocrypto.com/registry/btc-insights/
```

Do not set `AUTOPILOT_MCP_URL`. Do not paste tokens into git, chat, or the
plugin files.

If the host asks for plugin variables, accept the default
`BTC_INSIGHTS_MCP_URL` and leave `AUTOPILOT_MCP_URL` empty.

## 4. Try the public customer path

The registry may answer an unauthenticated MCP request with HTTP 401 and a
sign-in challenge. That is expected. This review packet does not create a
reviewer account.

Without signing in, a reviewer can still confirm:

1. The plugin installs with `AUTOPILOT_MCP_URL` unset.
2. Skills load, including `connect-btc-insights-mcp`.
3. The host sees MCP config from `mcp.json` and from `.mcp.json`.
4. A request to the public registry URL reaches the customer path (401
   sign-in challenge or a successful MCP handshake, depending on host auth).
5. The plugin client, if used, stays detect-and-stop on HTTP 402 and does
   not pay.

If the host completes the registry sign-in with an account the reviewer
already has, try a read-only prompt such as:

- "Use TerraHash BTC Insights to list available tools."
- "Give a Bitcoin network overview if that tool is available."

Stop if a tool would write, pay, or control equipment.

## 5. Local repo checks (optional)

```sh
python3 scripts/validate_skills.py
python3 scripts/validate_mcp_json.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_pins.py
python3 scripts/validate_x402_facts.py
python3 scripts/validate_store.py
```

## Out of scope for this review packet

- Creating accounts or issuing credentials
- Paying the separate x402 endpoint
- Operator loopback Autopilot MCP
- Marketplace form submission

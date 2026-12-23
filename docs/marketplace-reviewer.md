# TerraHash Autopilot plugin: how to test it

The TerraHash Autopilot plugin is read-only and advisory. It reads Bitcoin
network and mining-market data and gives advisory output. It does not
control miners, pools, or wallets, does not trade, and does not make
payments. During this test you do not need to pay for anything or change
any account settings.

This packet does not create a reviewer account and does not include
credentials.

**Privacy and terms**

- Privacy Policy: https://rynocrypto.com/privacy/
- Terms of Service: https://rynocrypto.com/terms/

**1. Install the plugin**

1. Install **terrahash-autopilot** from the public repository. This
   repository does not submit a marketplace listing.
2. If you install from the public repository:
   - In Cursor, import
     `https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin`
     under **Dashboard, Plugins & MCPs, Team marketplaces, Import from a
     repository**, then install **terrahash-autopilot**. Without a team
     marketplace, copy `plugins/terrahash-autopilot` to
     `~/.cursor/plugins/local/terrahash-autopilot` and reload Cursor.
   - Grok Build Agents Window discovers `plugins/terrahash-autopilot/mcp.json`.
     Grok Build CLI marketplace discovers
     `plugins/terrahash-autopilot/.mcp.json`. Both files list only
     `btc-insights` and keep the `${BTC_INSIGHTS_MCP_URL}` placeholder.
   - Optional command-line client:
     `python3 -m pip install "git+https://github.com/Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin.git#subdirectory=plugins/terrahash-autopilot"`
     (requires Python 3.12 or later).
3. When the plugin asks for configuration, set `BTC_INSIGHTS_MCP_URL` to
   the public BTC Insights registry URL:
   `https://mcp-gateway.rynocrypto.com/registry/btc-insights/`
4. Leave `AUTOPILOT_MCP_URL` unset. It is optional and operator/debug only.
   A customer marketplace install does not need it. The shipped MCP files
   do not declare an Autopilot server, so the host does not try to load
   one when that variable is empty.

**2. Sign in**

1. The BTC Insights registry asks for a sign-in. The intended reviewer
   path is the marketplace host's own OAuth prompt (Grok Build or
   Cursor), not the bundled `autopilot-plugin` CLI. When the host shows
   the sign-in prompt, sign in only if a reviewer account is supplied
   with this submission.
2. **Open item:** no reviewer account or credentials are documented yet.
   None are included in this packet. Do not invent them. Without an
   account, the registry may answer an unauthenticated request with HTTP
   401 and a sign-in challenge. That is expected.
3. Do not enter API keys or tokens. The plugin does not need them from
   you. The CLI uses a static `BTC_INSIGHTS_MCP_TOKEN` and has no OAuth
   flow; that token is operator-only and is not part of this review.

**3. Try the plugin (read-only)**

Without signing in, a reviewer can still confirm:

1. The plugin installs with `AUTOPILOT_MCP_URL` unset.
2. Skills load, including `connect-btc-insights-mcp`.
3. The host sees MCP config from `mcp.json` and from `.mcp.json`.
4. A request to the public registry URL reaches the customer path (401
   sign-in challenge or a successful MCP handshake, depending on host
   auth).

If a reviewer account is later supplied and the host completes the
registry sign-in, ask the assistant the following, one at a time:

1. "List the tools available from the TerraHash plugin." Expected: a list
   of read-only tools.
2. "Give me a Bitcoin network overview." Expected: a network snapshot with
   source and provenance information.
3. "What is the current Bitcoin hashprice in USD?" Expected: a hashprice
   reading with provenance. If the data is demo or fixture data, the
   answer should say so.
4. "Ask the plugin to change a miner setting." Expected: the plugin does
   not offer or perform control actions. It stays read-only and advisory.

If a tool reports that payment is required, stop. The plugin does not pay,
and this test does not need a paid call.

**4. Support**

- General contact: contact@rynocrypto.com
- Security contact: https://rynocrypto.com/.well-known/security.txt

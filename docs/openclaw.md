# OpenClaw — docs-only stub

**Status:** docs-only. No OpenClaw-specific plugin package is shipped here.

## Customer / operator MCP config

OpenClaw stores remote MCP definitions under `mcp.servers` (Control UI →
Settings → MCP, or `openclaw mcp add`). Prefer Streamable HTTP to the registry:

```json5
{
  mcp: {
    servers: {
      "btc-insights": {
        url: "https://mcp-gateway.rynocrypto.com/registry/btc-insights/",
        transport: "streamable-http",
        auth: "oauth",
        enabled: true
      }
    }
  }
}
```

Verify with `openclaw mcp doctor btc-insights --probe` (or the current CLI
equivalent). Keep credentials out of committed config; use OpenClaw’s supported
secret mechanisms.

Upstream shape reference: [Connect MCP servers](https://docs.openclaw.ai/tools/mcp).

## Boundaries

- Customers never Tailscale; use the public registry URL above.
- Autopilot MCP stays operator/loopback until publicly listed.
- Paid x402 is Gate 2 — not implemented by adding an OpenClaw MCP entry.
- OpenClaw can also *serve* as an MCP server (`openclaw mcp serve`); that is
  unrelated to connecting *to* TerraHash and is out of scope for this plugin.

# Changelog

## 0.1.0 - 2026-12-07

- Direct streamable HTTP client for `apps/autopilot-mcp` and the vendored BTC Insights MCP server.
- Negotiates MCP `2025-06-18` only.
- CLI: `autopilot-plugin init`, `doctor`, `list-services`, and `call`.
- `init --mcp-json` writes host URL placeholders only. It does not write a bearer header.
- `init` checks every output path before it writes.
- `doctor` connects even when discovery is cached, and one unreachable server does not drop the other.
- Demo evidence, including an Autopilot `demo:` source version, is labeled `fixture`. Missing freshness is `unknown`.
- Discovery cache entries are scoped to the endpoint URL. A read-only timeout retries from the discovery of that call, including a zero cache TTL.
- A malformed 2020-12 tool schema is rejected before the tool is exposed. Config reads that fail, and unexpected command failures, stay fixed messages.
- A finished session is deleted with the pinned revision header. A rejected revision is not copied onto that request.
- Discovery results handed to callers are copies, so a mutated list cannot authorize a tool.
- `init` refuses to write the config and `--mcp-json` to the same path.
- Bearer tokens are sent only to `https` or to loopback `http`.
- Autopilot URLs must be loopback until a per-request credential exists.
- A tool result over 100000 bytes or 32 levels deep is refused whole.
- A URL with userinfo is refused at the client boundary before a session opens.

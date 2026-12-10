# Security Policy

## Supported versions

This repository publishes guidance, the Cursor plugin, and the direct MCP
client `autopilot-plugin` (no network server). The client does not log tokens.
Treat the default branch as the supported surface.

## Reporting a vulnerability

Prefer **GitHub private vulnerability reporting** on this repository
(Security → Report a vulnerability) when available.

Do not open a public issue with secrets, credentials, customer data, or
exploit detail. Do not invent an email contact in this file.

## Scope notes

- Skills and prompts are **not** authorization. Upstream Autopilot / BTC Insights
  enforce policy server-side.
- Never commit `.env` files, API keys, tokens, or private endpoint credentials.
- MCP URLs in shipped config are placeholders; verified production hostnames are documented in `docs/production-endpoints.md` only (no secrets, no unpaid origin bypass).

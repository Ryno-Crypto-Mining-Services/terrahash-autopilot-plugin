---
name: connect-autopilot-mcp
description: >-
  Configure a host MCP client for TerraHash Autopilot's read-only MCP adapter.
  Use when connecting Cursor or another MCP host to Autopilot profitability
  tools. Operator/loopback until a public registry listing is approved.
---

# Connect Autopilot MCP

An agent skill (Agent Skills `SKILL.md` convention). It is guidance for a host
agent, not an MCP schema and not an A2A wire artifact.

## Purpose

Point an MCP host at Autopilot's thin read-only MCP adapter and call only the
verified tool surface. Do not stand up a second MCP server in this plugin repo.

## Upstream evidence

- Repository: `terrahash-autopilot` / `apps/autopilot-mcp`
- Evidence SHA: `5d5fb3e952bbe2df50ea2453f9bb309f17796d72`
- Protocol: MCP `2025-06-18` (`protocol-lock/pins.yaml`)
- Registration artifacts: `publishable: false`

## Prerequisites

- Autopilot MCP is reachable on an **operator-supplied** URL.
- Operator has added an Autopilot MCP server and set `AUTOPILOT_MCP_URL`.
  Shipped plugin `mcp.json` / `.mcp.json` do not include that server.
- Prefer loopback for local demos: `http://127.0.0.1:18100/mcp`.
- Tailscale MagicDNS is an operator pattern only (customers never Tailscale):
  `http://terrahash-autopilot-mcp.<tailnet>:18100/mcp`.
- Do not claim a public Autopilot Custom Connector until listing is approved.

## Verified tool surface (at evidence SHA)

| Tool | Agent backend |
|---|---|
| `estimate_mining_profitability` | `profitability-advisor` |

Default invoke mode upstream is **in-process**; HTTP loopback is for hosts.

## Supported client

The client that negotiates MCP `2025-06-18` is the `autopilot-plugin` command in this plugin (`src/autopilot_client_core`). Install that package from this public repository; see the repository README. This plugin's `mcp.json` is a host pointer with URL placeholders. It does not negotiate the revision, and it must not carry a bearer token.

## Constraints

- Read-only. No writes, payments, miner/pool control, or `publish_agent_card`.
- Demo/fixture data with provenance labels — do not relabel as live.
- Skills do not authorize calls; upstream policy does.
- Never invent unverified public Cloudflare / internet FQDNs in config.
  BTC Insights production public paths are documented in repository
  `docs/production-endpoints.md` (customers never Tailscale).

## Related skills

- `estimate-mining-profitability` — call shape and failure modes
- `connect-autopilot-a2a` — sibling A2A adapter (not this MCP server)

## Related MCP artifacts

- Shipped `mcp.json` / `.mcp.json` do not include the Autopilot server.
  Customer marketplace install leaves `AUTOPILOT_MCP_URL` unset.
- Operator loopback example: `fixtures/mcp.example.json` in this plugin

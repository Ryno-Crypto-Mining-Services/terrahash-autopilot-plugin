# TerraHash Autopilot plugin — architecture

> Source repo: `Ryno-Crypto-Mining-Services/terrahash-autopilot-plugin` (public), `main` @ `cd686e0c566ce09e5aa55323393c70e2a6fe19be`
> Source paths: `README.md`, `pyproject.toml`, `plugins/terrahash-autopilot/` (listing), `plugins/terrahash-autopilot/mcp.json`, `plugins/terrahash-autopilot/src/autopilot_client_core/` (listing), `.../client.py`, `.../transport.py`
> Date: 2026-12-17 · Author agent: Technical Writer
> Status: PROPOSAL for `docs/architecture.md`. Not merged. Needs Tech Lead accuracy review, security review and Secrets Hunter scan, and Elvis's written OK before any PR.
> Layout: per Elvis's decision on 2026-12-17 (10:22 PM MT), the primary architecture diagram is inline in the `## Architecture` section of `README.md`. This page holds the secondary flows, tables and provenance.

Public repository (`private: false`). This page describes only the shipped plugin client and the public services its README names. It contains no internal hostnames, deployment topology, keys or unreleased features. No release tags exist in this repo.
Labels: `[VERIFIED IMPLEMENTATION]`, `[DOCUMENTED, unverified]`.

## Primary diagram

The primary architecture diagram is inline in the `## Architecture` section of [`README.md`](../README.md). The tables below describe the same components.

## Components

| Component | Evidence | Label |
|---|---|---|
| Host config | `plugins/terrahash-autopilot/mcp.json` and `.mcp.json` define `autopilot` and `btc-insights` servers with URL placeholders | [VERIFIED IMPLEMENTATION] |
| Client scope | `client.py` docstring: "Discover the two MCP servers, list allowlisted tools, and call one of them."; `split_tool` accepts server ids `autopilot` and `btc-insights` only | [VERIFIED IMPLEMENTATION] |
| Allowlist | `client.py` raises "tool is not allowlisted for read-only calls" | [VERIFIED IMPLEMENTATION] |
| Transport | `transport.py`: streamable HTTP via the MCP SDK; protocol header pinned; session ended with DELETE | [VERIFIED IMPLEMENTATION] |
| Pinned revision | README: client "speaks MCP `2025-06-18` only" | [DOCUMENTED, unverified] |
| HTTP 402 | README: "HTTP 402 is detect-and-stop: the client does not pay" | [DOCUMENTED, unverified] |
| A2A skill | README lists `connect-autopilot-a2a` | [DOCUMENTED, unverified] (skill content not read) |

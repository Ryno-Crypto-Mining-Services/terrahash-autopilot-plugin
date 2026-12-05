# Changelog

All notable changes to this project are documented in this file.

## [0.1.1] — Unreleased

### Added

- `docs/endpoints.md` — customer mcp-gateway-registry URLs vs operator loopback/Tailscale.
- Claude Desktop fixtures: `fixtures/claude-desktop.mcp-remote.example.json`,
  `fixtures/claude-custom-connector.example.md`.
- Host matrix expansion for Claude Custom Connectors, ChatGPT/Grok packaging
  honesty, OpenClaw docs-only.
- `docs/hermes.md` + `fixtures/hermes-mcp.example.yaml` — Hermes free OBO
  `mcp_servers` config and Gate 2 paid-path dependency (no settle scripts).
- `docs/chatgpt.md` — ChatGPT packaging research (Custom MCP vs Agent Plugins;
  no package invented). Light stubs: `docs/grok.md`, `docs/openclaw.md`.

### Changed

- `docs/hosts.md`, README, skills, AGENTS/CLAUDE mirrors — document approved
  BTC Insights registry path; Autopilot remains operator/loopback until listed.
- Plugin manifest `0.1.1`; variable descriptions cite registry customer URL.
- `fixtures/mcp.example.json` uses registry URL for BTC Insights.
- Pin Claude Desktop fixture to `mcp-remote@0.17.4`; document `tools/list`
  (not `tools.list`) for registry OBO status.
- Validator requires exact `mcp-remote@x.y.z` (rejects `@latest` / `@next`).
- Harden mcp-remote pin rules (AppSec C1/C2/L1–L5): `npx` only, exact
  `mcp-remote@0.17.4`, reject `--package`/`-p`, shell wrappers/metacharacters,
  case/ZWSP/`npm:`/tarball bypasses, leading-zero versions; pin-check every
  stdio JSON fixture. Unit tests under `tests/`.
- Exact-token pin compare (boundary trim only); reject embedded ZWSP/spaces
  instead of normalizing them away (Copilot r4813394483).
- Strict npx layout: only `-y`/`--yes` before package; reject `-c`/`--call`;
  require exact pin as first positional (Copilot r4813409911 / r4813409937).
- Reject stdio `env.npm_config_*` (L6) and `%VAR%` URL placeholders (L7).
- Allow legitimate URL `%HH` encodings; decode then reject residual `%` / bang
  forms (C1/C2/L7/L10), including `%25HOST%25` and hex-leading `%A0HOST%`.
  Closed `!VAR!` checked post-decode; unclosed bang raw-only (allow `%21docs`).
  Reject ambiguous `%HH%` in host/query (e.g. `%AB%CD`); allow path C1 encodings.
- Deny stdio env `NODE_OPTIONS`/`LD_PRELOAD`/`PATH`/`DYLD_*`/`npm_config_*` plus
  `NODE_PATH`/`LD_LIBRARY_PATH`/`BASH_ENV`/`ENV`/`PYTHONPATH`/`JAVA_TOOL_OPTIONS`
  (L8); normalize dashed/ZWSP keys (L9).

## [0.1.0] — 2026-11 (scaffold)

### Added

- Cursor Plugin scaffold (`.cursor-plugin/plugin.json`, `mcp.json` placeholders).
- Six host skills for Autopilot MCP/A2A and BTC Insights MCP read surfaces.
- Thin `AGENTS.md` mirrors (`CLAUDE.md`, Copilot instructions, boundaries rule).
- Docs: hosts, security/provenance, protocol pin mirror.
- Stdlib validators + SHA-pinned CI (`validate` + `detect-secrets`).
- Apache-2.0 `LICENSE`.

# Agent guidelines — terrahash-autopilot-plugin

Canonical instructions for humans and coding agents working in this repository.

## What this repo is

A **Cursor Plugin + portable Agent Skills** package, plus the published direct
MCP client `autopilot-plugin`, that teaches host agents how to connect to
TerraHash Autopilot MCP/A2A and BTC Insights MCP.

It is a **host connector** package (founder Phase C) and a copy of the upstream
client. It is not an agent runtime, not a second MCP/A2A server, and not a
deployable container/Helm chart. The client lives at
`plugins/terrahash-autopilot` and is indexed by
`.cursor-plugin/marketplace.json`. That index is this repository's plugin
store. It is not a cursor.com/marketplace submission.

## What this repo is not

- Not a FastMCP / A2A / Worker server. `plugins/terrahash-autopilot/src/` is the direct MCP client copied from upstream, not a server runtime.
- Not submitted to cursor.com/marketplace. The repo-local store index is `.cursor-plugin/marketplace.json`.
- Not authority for tool catalogs — Autopilot apps and BTC Insights
  `catalog.yaml` win on conflict.
- Not a place to invent unverified public FQDNs, enable registries from this
  repo, or ship secrets. Verified production hostnames belong in
  `docs/production-endpoints.md`.

## Upstream evidence (inspection baseline)

| Upstream | Evidence SHA | Role |
|---|---|---|
| `terrahash-autopilot` | `5d5fb3e952bbe2df50ea2453f9bb309f17796d72` | MCP/A2A adapters + `protocol-lock/pins.yaml` (skill evidence) |
| `terrahash-autopilot` `packages/client-core` | `66c477fc3721ddf0b79f5dcd0c412b524cf51f7e` | Direct client published at `plugins/terrahash-autopilot` |
| `btc-insights-mcp-server` | `b24e0a2704f697d7194785c14b3a5aa353228f7d` | Catalog-driven MCP tools; A2A runtime **not** implemented |

Protocol pins: MCP `2025-06-18`, A2A `0.3.0`, `publishable: false`. See
`docs/protocol-pins.md`.

## Principles

1. **Skills are guidance, not enforcement.** Server-side policy and approvals
   live upstream (`execution.py` / Autopilot Phase 1 policy). Never treat a
   skill or prompt as authorization.
2. **Read-only Phase 1.** No miner/pool writes, trading, withdrawals, payment
   routes, `publish_agent_card`, or shell-as-product tools via this plugin.
3. **Placeholders only in shipped config.** Use `${BTC_INSIGHTS_MCP_URL}` in
   `mcp.json` and `.mcp.json`. Keep `AUTOPILOT_MCP_URL` operator-only and out of
   those shipped customer files. Document loopback, operator
   Tailscale MagicDNS **patterns**, and **verified** production hostnames from
   `docs/production-endpoints.md`. Never invent unverified public hostnames.
4. **Evidence over assumption.** Do not claim marketplace readiness, BTC
   Insights A2A wire support, or live endpoints you did not verify. Production
   BTC Insights open-for-business is paid MCP via x402 (not product HTTP
   settle).
5. **Upstream wins.** If a skill disagrees with Autopilot or BTC Insights
   source/tests, fix the skill — do not relax the skill to “paper over” drift.
6. **Minimal allowlists.** Validators may pin tool ids; do not vendor full
   upstream catalogs.

## Drift control

- `AGENTS.md` is the single source of truth for **contributors** to this repo.
- Thin contributor mirrors: `CLAUDE.md`, `.github/copilot-instructions.md` —
  point here; do not duplicate policy.
- `plugins/terrahash-autopilot/rules/terrahash-boundaries.mdc` is **host-facing**
  (loaded into workspaces that install the plugin). Keep it read-only/provenance/placeholder guidance —
  do not put contributor-only “do not edit this repo” policy there.
- Skills use Agent Skills `SKILL.md` convention (same shape as
  `terrahash-mcp-server-template`).

## Validation

```bash
python3 --version   # expect >= 3.12
python3 scripts/validate_skills.py
python3 scripts/validate_mcp_json.py
python3 -m unittest discover -s tests -v
python3 scripts/validate_pins.py
python3 scripts/validate_x402_facts.py
python3 scripts/validate_store.py
```

Paid MCP amount, payTo, URL, and the exactly-8 public tool names are locked in
`docs/x402-paid-mcp-facts.md` and enforced by `validate_x402_facts.py`.

CI runs the same validators, unit tests, and `detect-secrets` against
`.secrets.baseline`. No live MCP calls in default CI.

## Forbidden in incidental PRs

- LICENSE/CODEOWNERS changes beyond already-approved Apache-2.0 (no guessed owners).
- CD, Docker, GHCR, Helm, or a cursor.com/marketplace submission.
- Root Agent Plugins `plugin.json` (Cursor-first; dual manifest deferred).
- A second copy of the client outside `plugins/terrahash-autopilot`. The store source stays a bare directory name.
- Enabling ans-registry / mcp-gateway-registry publication from this repo.
- Concrete secrets, customer data, or unpaid origin bypass instructions.

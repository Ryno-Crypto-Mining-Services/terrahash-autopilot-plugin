# DEVELOPMENT_PLAN — terrahash-autopilot-plugin

Repo-local milestones only (not Autopilot WP numbering).

**Upstream evidence SHAs (bump deliberately):**

| Upstream | SHA |
|---|---|
| terrahash-autopilot | `5d5fb3e952bbe2df50ea2453f9bb309f17796d72` |
| btc-insights-mcp-server | `b24e0a2704f697d7194785c14b3a5aa353228f7d` |

| Milestone | Work packages | Exit criteria |
|---|---|---|
| **P0 — Evidence baseline** | Record target + upstream SHAs; proposal approved | Elvis approval recorded |
| **P1 — Scaffold merge** | Files per proposal §4–§5; CI green on validators | Public `main` installable as Cursor plugin with placeholders; README honesty |
| **P2 — Host docs hardening** | Expand `docs/hosts.md` + `docs/endpoints.md`; Claude Custom Connector + mcp-remote fixtures; ChatGPT/Grok/Hermes/OpenClaw honesty | Customer registry URL documented; Tailscale operator-only; no invented FQDNs |
| **P3 — Skill coverage ratchet** | Add skills only when upstream tools are stable and host-useful | Each skill cites catalog/tool id + upstream SHA; validator allowlist updated |
| **P4 — Endpoint binding** | Autopilot public registry path when listed; keep BTC Insights registry as customer default | Variables documented; no unpaid origin bypass; Gate 2 paid path called out |
| **P5 — Distribution** | Marketplace / dual Agent Plugin manifest / release tags | Explicit Elvis go |

**Status notes**

- P1: merged (`94abd3c` / PR #1).
- P2: Claude/Cursor hosts + Hermes notes (client-connectors PR).
- Paid MCP / CDP Bazaar: depends on Gate 2 (Cloudflare PR #85); not a P2 blocker for free OBO docs.
- ChatGPT: packaging research documented (`docs/chatgpt.md`); no Agent Plugins
  package invented. Grok/OpenClaw: light docs-only stubs.

Alignment: supports founder **Phase C (dual MCP+A2A host connectors)**. Does not
implement Phase A agents, Phase B x402 settle, or Nexus UI. Does not enable
ans-registry Helm or Official Registry publish from this repository.

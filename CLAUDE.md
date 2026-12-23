Follow `AGENTS.md`.

- This repo is a host connector plugin (skills + MCP placeholders) and the published `autopilot-plugin` client under `plugins/terrahash-autopilot`. It is not a server runtime. The store index is `.cursor-plugin/marketplace.json`.
- Skills are guidance only; enforcement is upstream and server-side.
- Use `${BTC_INSIGHTS_MCP_URL}` in shipped `mcp.json` / `.mcp.json`.
  Keep `AUTOPILOT_MCP_URL` operator-only. Never invent unverified public
  FQDNs. Verified production URLs: `docs/production-endpoints.md`.
- Do not claim BTC Insights A2A runtime support or marketplace readiness.
- Run `python3 scripts/validate_skills.py`, `validate_mcp_json.py`,
  `python3 -m unittest discover -s tests -v`, `validate_pins.py`,
  `validate_x402_facts.py`, and `validate_store.py` before proposing changes.

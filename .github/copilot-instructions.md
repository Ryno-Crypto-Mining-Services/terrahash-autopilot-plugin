Follow `AGENTS.md`. Key rules: this repository is a Cursor plugin / skills host
connector plus the published `autopilot-plugin` client under
`plugins/terrahash-autopilot`; the store index is `.cursor-plugin/marketplace.json`;
enforcement is server-side upstream; MCP URLs in shipped config are `${VAR}`
placeholders; document only verified production FQDNs from
`docs/production-endpoints.md` (never invent unverified ones); never claim BTC
Insights A2A wire support or a cursor.com/marketplace listing; run
`python3 scripts/validate_skills.py`, `python3 scripts/validate_mcp_json.py`,
`python3 -m unittest discover -s tests -v`, `python3 scripts/validate_pins.py`,
and `python3 scripts/validate_store.py` before proposing changes.

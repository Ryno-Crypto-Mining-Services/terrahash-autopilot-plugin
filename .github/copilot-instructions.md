Follow `AGENTS.md`. Key rules: this repository is a Cursor plugin / skills host
connector only; enforcement is server-side upstream; MCP URLs use `${VAR}` in
`mcp.json`; document only the Project-approved registry hostname in
`docs/endpoints.md` (no invented FQDNs); customers never Tailscale; never claim
BTC Insights A2A wire support or paid x402 readiness without evidence; run
`python3 scripts/validate_skills.py`, `python3 scripts/validate_mcp_json.py`,
`python3 -m unittest discover -s tests -v`, and `python3 scripts/validate_pins.py`
before proposing changes.

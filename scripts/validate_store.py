#!/usr/bin/env python3
"""Validate the Cursor plugin store index and the published client pin."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".cursor-plugin" / "marketplace.json"
PLUGIN_DIR = ROOT / "plugins" / "terrahash-autopilot"
PLUGIN_JSON = PLUGIN_DIR / ".cursor-plugin" / "plugin.json"
PROTOCOL = PLUGIN_DIR / "src" / "autopilot_client_core" / "protocol.py"
PYPROJECT = PLUGIN_DIR / "pyproject.toml"
PACKAGE_README = PLUGIN_DIR / "README.md"

UPSTREAM_SHA = "66c477fc3721ddf0b79f5dcd0c412b524cf51f7e"  # pragma: allowlist secret
EXPECTED_MCP = "2025-06-18"
MCP_DEP = "mcp>=1.30.0,<1.31"
NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$")
SOURCE_RE = re.compile(r"^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$")
MARKETPLACE_KEYS = frozenset({"name", "owner", "metadata", "plugins"})
ENTRY_KEYS = frozenset({"name", "source", "description", "minClientVersions"})
FORBIDDEN_REVISIONS = ("2025-11-25", "2026-07-28", "LATEST_PROTOCOL_VERSION")


def _fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def _load(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        _fail(f"missing file: {path}")
    except json.JSONDecodeError as exc:
        _fail(f"invalid JSON in {path}: {exc}")


def _check_marketplace(doc: object) -> None:
    if not isinstance(doc, dict):
        _fail("marketplace.json must be an object")
    extra = set(doc) - MARKETPLACE_KEYS
    if extra:
        _fail(f"marketplace.json has unsupported keys: {sorted(extra)}")
    if doc.get("name") != "terrahash-autopilot":
        _fail("marketplace name must be terrahash-autopilot")
    owner = doc.get("owner")
    if not isinstance(owner, dict) or not owner.get("name"):
        _fail("marketplace owner.name is required")
    metadata = doc.get("metadata")
    if not isinstance(metadata, dict) or metadata.get("pluginRoot") != "plugins":
        _fail("metadata.pluginRoot must be plugins")
    plugins = doc.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1:
        _fail("marketplace must list exactly the terrahash-autopilot plugin")
    entry = plugins[0]
    if not isinstance(entry, dict):
        _fail("plugin entry must be an object")
    extra_entry = set(entry) - ENTRY_KEYS
    if extra_entry:
        _fail(f"plugin entry has unsupported keys: {sorted(extra_entry)}")
    name = entry.get("name")
    source = entry.get("source")
    if not isinstance(name, str) or NAME_RE.fullmatch(name) is None:
        _fail("plugin entry name is not a bare kebab-case identifier")
    if name != "terrahash-autopilot":
        _fail("plugin entry name must be terrahash-autopilot")
    if not isinstance(source, str) or SOURCE_RE.fullmatch(source) is None or "/" in source:
        _fail("plugin source must be a bare directory name under plugins/")
    if source != name:
        _fail("plugin source must match the plugin name")
    plugin_json = ROOT / "plugins" / source / ".cursor-plugin" / "plugin.json"
    if plugin_json != PLUGIN_JSON or not plugin_json.is_file():
        _fail(f"plugin source does not resolve to {PLUGIN_JSON}")
    manifest = _load(plugin_json)
    if not isinstance(manifest, dict) or manifest.get("name") != name:
        _fail("plugin.json name must match the marketplace entry")


def _check_client() -> None:
    if not PROTOCOL.is_file() or not PYPROJECT.is_file() or not PACKAGE_README.is_file():
        _fail("published client is missing protocol.py, pyproject.toml, or README.md")
    protocol = PROTOCOL.read_text(encoding="utf-8")
    if f'PINNED_PROTOCOL_VERSION: Literal["{EXPECTED_MCP}"] = "{EXPECTED_MCP}"' not in protocol:
        _fail(f"client protocol pin must stay {EXPECTED_MCP}")
    pyproject = PYPROJECT.read_text(encoding="utf-8")
    if MCP_DEP not in pyproject:
        _fail(f"pyproject must keep the mcp pin {MCP_DEP}")
    readme = PACKAGE_README.read_text(encoding="utf-8")
    if UPSTREAM_SHA not in readme:
        _fail("package README must record the upstream client commit")
    src = PLUGIN_DIR / "src" / "autopilot_client_core"
    for path in sorted(src.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for item in FORBIDDEN_REVISIONS:
            if item in text:
                _fail(f"{path.relative_to(ROOT)} contains {item}")
        pem_markers = ("BEGIN " + "PRIVATE KEY", "BEGIN " + "OPENSSH PRIVATE KEY")
        if any(marker in text for marker in pem_markers):
            _fail(f"{path.relative_to(ROOT)} contains a private key")


def main() -> None:
    if (ROOT / ".cursor-plugin" / "plugin.json").exists():
        _fail("root .cursor-plugin/plugin.json would make the store entry source ambiguous")
    _check_marketplace(_load(MARKETPLACE))
    _check_client()
    print(f"OK: store index points at plugins/terrahash-autopilot (MCP {EXPECTED_MCP})")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate mcp.json placeholders against .cursor-plugin/plugin.json variables."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = ROOT / "plugins" / "terrahash-autopilot"
MCP_JSON = PLUGIN_ROOT / "mcp.json"
DOT_MCP_JSON = PLUGIN_ROOT / ".mcp.json"
PLUGIN_JSON = PLUGIN_ROOT / ".cursor-plugin" / "plugin.json"
PAID_X402_HOST = "x402.rynocrypto.com"
CUSTOMER_BTC_INSIGHTS_URL = (
    "https://mcp-gateway.rynocrypto.com/registry/btc-insights/"
)
EXAMPLE_JSON = PLUGIN_ROOT / "fixtures" / "mcp.example.json"
FIXTURES_DIR = ROOT / "fixtures"
CLAUDE_REMOTE_JSON = FIXTURES_DIR / "claude-desktop.mcp-remote.example.json"

PLACEHOLDER_RE = re.compile(r"\$\{([A-Z][A-Z0-9_]*)\}")
# Exact reviewed pin — no leading zeros, no mutable tags.
REQUIRED_MCP_REMOTE_PIN = "mcp-remote@0.17.4"
MCP_REMOTE_PIN_RE = re.compile(
    r"^mcp-remote@(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"
)
ALLOWED_COMMANDS = frozenset({"npx"})
# Only yes-flags before the package; reject -c/--call and all other npx options.
ALLOWED_NPX_FLAGS = frozenset({"-y", "--yes"})
ALLOWED_POST_PIN_FLAGS = frozenset({"--transport"})
ALLOWED_POST_PIN_FLAG_VALUES = frozenset({"http-only"})
# Customer marketplace install ships only the public BTC Insights server.
# Autopilot MCP stays operator/debug and is not interpolated on that path.
REQUIRED_SERVERS = ("btc-insights",)
REQUIRED_VARS = ("AUTOPILOT_MCP_URL", "BTC_INSIGHTS_MCP_URL")
# Detection-only: find mcp-remote-related args without accepting altered tokens.
_DETECT_STRIP_RE = re.compile(
    r"[\s\u00a0\u1680\u2000-\u200f\u2028\u2029\u202f\u205f\u3000\ufeff]+"
)
_SHELL_META_RE = re.compile(r"(?:&&|[;&|`$]|\n|\r)")
_PACKAGE_FLAG_RE = re.compile(r"^(?:--package(?:=|$)|-p(?:=|$))", re.IGNORECASE)
# Percent-encoding (%HH); decode before residual-% / bang checks (C2: %25HOST%25).
_HEX_PERCENT_RE = re.compile(r"%[0-9A-Fa-f]{2}")
# Two-hex Windows %AB% is ambiguous with encoding; reject in host/query only.
_AMBIGUOUS_HEX_ENV_RE = re.compile(r"%[0-9A-Fa-f]{2}%")
_BANG_ENV_RE = re.compile(r"![A-Za-z0-9_][A-Za-z0-9_.-]*!")
_UNCLOSED_BANG_RE = re.compile(r"![A-Za-z0-9_]")
_ENV_KEY_NOISE_RE = re.compile(
    r"[\s\u00a0\u1680\u2000-\u200f\u2028\u2029\u202f\u205f\u3000\ufeff]+"
)
_ENV_KEY_OK_RE = re.compile(r"^[A-Za-z0-9_]+$")
_DENIED_ENV_EXACT = frozenset(
    {
        "node_options",
        "ld_preload",
        "path",
        "node_path",
        "ld_library_path",
        "bash_env",
        "env",
        "pythonpath",
        "java_tool_options",
    }
)
_DENIED_ENV_PREFIXES = ("npm_config_", "dyld_")


def _fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def _load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        _fail(f"missing file: {path}")
    except json.JSONDecodeError as exc:
        _fail(f"invalid JSON in {path}: {exc}")


def boundary_trim(value: str) -> str:
    """Trim leading/trailing whitespace only — never delete embedded characters."""
    return value.strip()


def _detection_key(value: str) -> str:
    """Collapse spaces/ZWSP for detection only; never used as an accepted pin."""
    return _DETECT_STRIP_RE.sub("", value).casefold()


def _is_mcp_remote_related(trimmed: str) -> bool:
    key = _detection_key(trimmed)
    return "mcp-remote" in key


def _is_disallowed_install_form(trimmed: str) -> bool:
    key = _detection_key(trimmed)
    if _PACKAGE_FLAG_RE.match(trimmed) or _PACKAGE_FLAG_RE.match(key):
        return True
    if key.startswith("npm:"):
        return True
    if "mcp-remote" in key and (
        key.startswith("http://")
        or key.startswith("https://")
        or key.endswith(".tgz")
        or trimmed.casefold().endswith(".tgz")
    ):
        return True
    return False


def _validate_npx_arg_layout(server_name: str, string_args: list[str]) -> None:
    """Require allowlisted flags then exact pin as the first positional package."""
    index = 0
    while index < len(string_args):
        trimmed = boundary_trim(string_args[index])
        if trimmed in ALLOWED_NPX_FLAGS:
            index += 1
            continue
        if trimmed.startswith("-"):
            _fail(
                f"stdio fixture server {server_name} rejects npx option "
                f"{string_args[index]!r}; only {sorted(ALLOWED_NPX_FLAGS)} "
                "are allowed before the package "
                "(including rejection of -c/--call)"
            )
        break

    if index >= len(string_args):
        _fail(
            f"stdio fixture server {server_name} requires "
            f"{REQUIRED_MCP_REMOTE_PIN} as the first positional package"
        )

    pin_raw = string_args[index]
    pin = boundary_trim(pin_raw)
    if pin != REQUIRED_MCP_REMOTE_PIN or not MCP_REMOTE_PIN_RE.fullmatch(pin):
        _fail(
            f"stdio fixture server {server_name} requires "
            f"{REQUIRED_MCP_REMOTE_PIN} as the first positional package "
            f"(got {pin_raw!r})"
        )
    index += 1

    if index >= len(string_args):
        _fail(f"stdio fixture server {server_name} requires a URL after the pin")

    url = boundary_trim(string_args[index])
    if not (url.startswith("http://") or url.startswith("https://")):
        _fail(
            f"stdio fixture server {server_name} requires http(s) URL after pin "
            f"(got {string_args[index]!r})"
        )
    if _url_has_env_placeholder(url):
        _fail(
            f"stdio fixture server {server_name} rejects env URL placeholders "
            f"(got {string_args[index]!r})"
        )
    if _is_mcp_remote_related(url) or _is_disallowed_install_form(url):
        _fail(
            f"stdio fixture server {server_name} rejects package-like URL arg "
            f"(got {string_args[index]!r})"
        )
    index += 1

    while index < len(string_args):
        trimmed = boundary_trim(string_args[index])
        if trimmed in ALLOWED_POST_PIN_FLAGS:
            index += 1
            if index >= len(string_args):
                _fail(
                    f"stdio fixture server {server_name} flag {trimmed!r} "
                    "requires a value"
                )
            value = boundary_trim(string_args[index])
            if value not in ALLOWED_POST_PIN_FLAG_VALUES:
                _fail(
                    f"stdio fixture server {server_name} rejects "
                    f"{trimmed} value {string_args[index]!r}"
                )
            index += 1
            continue
        if trimmed.startswith("-") or _is_mcp_remote_related(trimmed):
            _fail(
                f"stdio fixture server {server_name} rejects trailing arg "
                f"{string_args[index]!r}"
            )
        _fail(
            f"stdio fixture server {server_name} rejects trailing arg "
            f"{string_args[index]!r}"
        )


def _percent_decode_hex(url: str) -> str:
    """Iteratively decode %HH so %25HOST%25 becomes %HOST% before checks."""

    def _decode_match(match: re.Match[str]) -> str:
        return chr(int(match.group(0)[1:], 16))

    previous = None
    decoded = url
    while previous != decoded:
        previous = decoded
        decoded = _HEX_PERCENT_RE.sub(_decode_match, decoded)
    return decoded


def _url_authority_path_query(url: str) -> tuple[str, str, str]:
    """Split http(s) URL into authority, path, and query/fragment (best-effort)."""
    rest = url.split("://", 1)[1] if "://" in url else url
    authority = rest
    path = ""
    query = ""
    if "/" in rest:
        authority, after = rest.split("/", 1)
        path = "/" + after
        for sep in ("?", "#"):
            if sep in path:
                path, _, tail = path.partition(sep)
                query = sep + tail
                break
        return authority, path, query
    for sep in ("?", "#"):
        if sep in rest:
            authority, _, tail = rest.partition(sep)
            return authority, "", sep + tail
    return authority, path, query


def _has_ambiguous_hex_env_placeholder(url: str) -> bool:
    """True for %HH% in host or query (Windows two-hex var vs encoding).

    Path may contain legitimate consecutive encodings (C1). Host %AB%CD and
    query ?q=%AB%CD are rejected before decode.
    """
    authority, _path, query = _url_authority_path_query(url)
    return bool(
        _AMBIGUOUS_HEX_ENV_RE.search(authority)
        or _AMBIGUOUS_HEX_ENV_RE.search(query)
    )


def _url_has_env_placeholder(url: str) -> bool:
    """True for bang env forms or residual % after decoding complete %HH.

    Decode (not scrub) so %25HOST%25 → %HOST% still fails. Closed !VAR! is
    checked on raw+decoded (%21HOST%21). Unclosed !VAR is raw-only so path
    encodings like %21docs are not false positives. Ambiguous %HH% in host
    or query is rejected before decode; path encodings are C1-allowed.
    """
    if _has_ambiguous_hex_env_placeholder(url):
        return True
    decoded = _percent_decode_hex(url)
    if _BANG_ENV_RE.search(url) or _BANG_ENV_RE.search(decoded):
        return True
    if _UNCLOSED_BANG_RE.search(url):
        return True
    return "%" in decoded


def _normalize_env_key(key: str) -> str:
    """Lowercase, map -→_, strip space/ZWSP — for denylist matching only."""
    return _ENV_KEY_NOISE_RE.sub("", key).replace("-", "_").casefold()


def _is_denied_env_key(normalized: str) -> bool:
    if normalized in _DENIED_ENV_EXACT:
        return True
    if any(normalized.startswith(prefix) for prefix in _DENIED_ENV_PREFIXES):
        return True
    # Noise-stripped keys (npm\u200bconfig_*) lose underscores between tokens.
    collapsed = normalized.replace("_", "")
    if collapsed.startswith("npmconfig") or collapsed.startswith("dyld"):
        return True
    return collapsed in {"nodeoptions", "ldpreload", "path"}


def _validate_stdio_env(server_name: str, entry: Mapping[str, object]) -> None:
    """Reject env keys that can bypass the reviewed pin or hijack the process."""
    if "env" not in entry:
        return
    env = entry.get("env")
    if not isinstance(env, dict):
        _fail(f"stdio fixture server {server_name} env must be an object")
    for key, value in env.items():
        if not isinstance(key, str) or not isinstance(value, str):
            _fail(
                f"stdio fixture server {server_name} env keys/values must be strings"
            )
        normalized = _normalize_env_key(key)
        if not _ENV_KEY_OK_RE.fullmatch(normalized):
            _fail(
                f"stdio fixture server {server_name} rejects env {key!r} "
                "(keys must normalize to [A-Za-z0-9_]+)"
            )
        if _is_denied_env_key(normalized):
            _fail(
                f"stdio fixture server {server_name} rejects env {key!r} "
                "(denied environment key)"
            )


def validate_stdio_entry(server_name: str, entry: Mapping[str, object]) -> None:
    """Reject mutable / shell-wrapped mcp-remote installs in a stdio MCP entry."""
    if "url" in entry:
        _fail(
            f"stdio fixture server {server_name} must not use url "
            "(stdio config uses command + mcp-remote)"
        )
    command = entry.get("command")
    if not isinstance(command, str) or not command:
        _fail(f"stdio fixture server {server_name} requires command")
    if command not in ALLOWED_COMMANDS:
        _fail(
            f"stdio fixture server {server_name} command must be one of "
            f"{sorted(ALLOWED_COMMANDS)} (got {command!r})"
        )

    args = entry.get("args")
    if not isinstance(args, list) or not args:
        _fail(f"stdio fixture server {server_name} requires args")

    string_args = [a for a in args if isinstance(a, str)]
    if len(string_args) != len(args):
        _fail(f"stdio fixture server {server_name} args must be strings")

    for raw in string_args:
        if _SHELL_META_RE.search(raw):
            _fail(
                f"stdio fixture server {server_name} rejects shell metacharacters "
                f"in args (got {raw!r})"
            )
        trimmed = boundary_trim(raw)
        if _is_disallowed_install_form(trimmed):
            _fail(
                f"stdio fixture server {server_name} rejects alternate mcp-remote "
                f"install forms (got {raw!r})"
            )

    _validate_stdio_env(server_name, entry)
    _validate_npx_arg_layout(server_name, string_args)


def _is_stdio_server_entry(entry: object) -> bool:
    return isinstance(entry, dict) and "command" in entry


def discover_stdio_json_fixtures(fixtures_dir: Path) -> list[Path]:
    """JSON fixtures under fixtures_dir whose mcpServers use stdio command form."""
    found: list[Path] = []
    if not fixtures_dir.is_dir():
        return found
    for path in sorted(fixtures_dir.glob("*.json")):
        data = _load_json(path)
        if not isinstance(data, dict):
            continue
        servers = data.get("mcpServers")
        if not isinstance(servers, dict):
            continue
        if any(_is_stdio_server_entry(entry) for entry in servers.values()):
            found.append(path)
    return found


def validate_stdio_fixtures(fixture_paths: Iterable[Path]) -> None:
    for path in fixture_paths:
        data = _load_json(path)
        if not isinstance(data, dict):
            _fail(f"{path} must be an object")
        servers = data.get("mcpServers")
        if not isinstance(servers, dict) or not servers:
            _fail(f"{path} mcpServers must be a non-empty object")
        for name, entry in servers.items():
            if not _is_stdio_server_entry(entry):
                continue
            if not isinstance(entry, dict):
                _fail(f"{path} server {name} must be an object")
            validate_stdio_entry(name, entry)


def _validate_mcp_document(
    path: Path, label: str, properties: Mapping[str, object]
) -> None:
    mcp = _load_json(path)
    if not isinstance(mcp, dict):
        _fail(f"{label} must be an object")
    servers = mcp.get("mcpServers")
    if not isinstance(servers, dict):
        _fail(f"{label} mcpServers must be an object")
    extra = set(servers) - set(REQUIRED_SERVERS)
    if extra:
        _fail(
            f"{label} has unexpected servers: {sorted(extra)}. "
            "Customer install ships only btc-insights so unset "
            "AUTOPILOT_MCP_URL is never interpolated"
        )
    for server_name in REQUIRED_SERVERS:
        entry = servers.get(server_name)
        if not isinstance(entry, dict):
            _fail(f"{label} missing server {server_name}")
        url = entry.get("url")
        if not isinstance(url, str):
            _fail(f"{label} {server_name}.url must be a string")
        placeholders = PLACEHOLDER_RE.findall(url)
        if not placeholders:
            _fail(f"{label} {server_name}.url must use a ${{VAR}} placeholder")
        for placeholder in placeholders:
            if placeholder not in properties:
                _fail(f"{label} uses undeclared variable {placeholder}")
        if "AUTOPILOT_MCP_URL" in placeholders:
            _fail(f"{label} must not interpolate AUTOPILOT_MCP_URL")

    raw_mcp = path.read_text(encoding="utf-8")
    if "http://" in raw_mcp or "https://" in raw_mcp:
        _fail(f"{label} must not embed concrete http(s) URLs; use placeholders")
    if "AUTOPILOT_MCP_URL" in raw_mcp:
        _fail(f"{label} must not reference AUTOPILOT_MCP_URL")


def _png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        _fail(f"{path.relative_to(ROOT)} is not a PNG")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def main() -> None:
    plugin = _load_json(PLUGIN_JSON)
    example = _load_json(EXAMPLE_JSON)

    if not isinstance(plugin, dict):
        _fail("plugin.json must be an object")
    if plugin.get("name") != "terrahash-autopilot":
        _fail("plugin.json name must be terrahash-autopilot")

    raw_plugin = PLUGIN_JSON.read_text(encoding="utf-8")
    if PAID_X402_HOST in raw_plugin:
        _fail("plugin.json must not advertise the paid x402 endpoint")

    logo = plugin.get("logo")
    if not isinstance(logo, str) or not logo:
        _fail("plugin.json logo must be a relative path")
    if logo.startswith("/") or ".." in Path(logo).parts:
        _fail("plugin.json logo must be a relative path inside the plugin")
    logo_path = (PLUGIN_ROOT / logo).resolve()
    try:
        logo_path.relative_to(PLUGIN_ROOT.resolve())
    except ValueError:
        _fail("plugin.json logo must stay inside the plugin directory")
    if not logo_path.is_file():
        _fail(f"plugin.json logo is missing: {logo}")
    suffix = logo_path.suffix.lower()
    if suffix not in {".png", ".svg"}:
        _fail("plugin.json logo must be a square PNG or SVG")
    if suffix == ".png":
        width, height = _png_dimensions(logo_path)
        if width != height or width < 48:
            _fail("plugin.json PNG logo must be square and at least 48x48")

    variables = plugin.get("variables")
    if not isinstance(variables, dict) or variables.get("type") != "object":
        _fail("plugin.json variables must be a JSON Schema object")
    properties = variables.get("properties")
    if not isinstance(properties, dict):
        _fail("plugin.json variables.properties must be an object")
    for var_name in REQUIRED_VARS:
        if var_name not in properties:
            _fail(f"plugin.json missing variable {var_name}")

    required = variables.get("required")
    if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
        _fail("plugin.json variables.required must be a string array")
    if "AUTOPILOT_MCP_URL" in required:
        _fail("AUTOPILOT_MCP_URL must not be required for marketplace install")
    if "BTC_INSIGHTS_MCP_URL" not in required:
        _fail("BTC_INSIGHTS_MCP_URL must remain required")
    btc_var = properties.get("BTC_INSIGHTS_MCP_URL")
    if not isinstance(btc_var, dict):
        _fail("plugin.json BTC_INSIGHTS_MCP_URL must be an object")
    if btc_var.get("default") != CUSTOMER_BTC_INSIGHTS_URL:
        _fail(
            "plugin.json BTC_INSIGHTS_MCP_URL default must be the public "
            "registry path"
        )

    _validate_mcp_document(MCP_JSON, "mcp.json", properties)
    if not DOT_MCP_JSON.is_file():
        _fail("missing plugins/terrahash-autopilot/.mcp.json for Grok Build CLI")
    _validate_mcp_document(DOT_MCP_JSON, ".mcp.json", properties)
    if MCP_JSON.read_bytes() != DOT_MCP_JSON.read_bytes():
        _fail("mcp.json and .mcp.json must stay identical")

    if not isinstance(example, dict) or "mcpServers" not in example:
        _fail("plugins/terrahash-autopilot/fixtures/mcp.example.json must contain mcpServers")

    stdio_fixtures = discover_stdio_json_fixtures(FIXTURES_DIR)
    if CLAUDE_REMOTE_JSON not in stdio_fixtures:
        _fail("expected Claude Desktop mcp-remote fixture among stdio fixtures")
    validate_stdio_fixtures(stdio_fixtures)

    print("OK: mcp.json, .mcp.json, and plugin.json variables consistent")


if __name__ == "__main__":
    main()

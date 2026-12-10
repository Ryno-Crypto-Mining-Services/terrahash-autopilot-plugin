"""`autopilot-plugin` command line. Prints JSON and does not print tokens."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from autopilot_client_core.client import AutopilotClient
from autopilot_client_core.config import (
    DEFAULT_CONFIG_TEXT,
    load_config,
    mcp_servers_document,
    resolve_runtime,
)
from autopilot_client_core.errors import ClientError, ConfigError, UpstreamError
from autopilot_client_core.jsonutil import JsonValue
from autopilot_client_core.redact import redact


def main(argv: list[str] | None = None) -> int:
    """Run one subcommand. Returns 0 on success, 1 on a client error, 2 on usage."""
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            return _init(args)
        return asyncio.run(_online(args))
    except ClientError as exc:
        _emit(exc.code, exc.message)
        return 1
    except Exception:
        _emit("upstream", "command failed")
        return 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autopilot-plugin")
    parser.add_argument("--config", default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init")
    init.add_argument("--force", action="store_true")
    init.add_argument("--mcp-json", default=None)

    sub.add_parser("doctor")
    sub.add_parser("list-services")

    call = sub.add_parser("call")
    call.add_argument("tool")
    call.add_argument("--arg", action="append", default=[])
    return parser


def _same_path(left: Path, right: Path) -> bool:
    return left.expanduser().resolve() == right.expanduser().resolve()


def _config_path(args: argparse.Namespace) -> Path:
    if isinstance(args.config, str) and args.config:
        return Path(args.config)
    env = os.environ.get("AUTOPILOT_PLUGIN_CONFIG", "").strip()
    if env:
        return Path(env)
    return Path("autopilot-plugin.yaml")


def _init(args: argparse.Namespace) -> int:
    path = _config_path(args)
    mcp_json = args.mcp_json
    destination = Path(mcp_json) if isinstance(mcp_json, str) and mcp_json else None
    if destination is not None and _same_path(path, destination):
        raise ConfigError("config and mcp json are the same path")
    if not args.force:
        if path.exists():
            raise ConfigError("config already exists")
        if destination is not None and destination.exists():
            raise ConfigError("mcp json already exists")
    path.write_text(DEFAULT_CONFIG_TEXT, encoding="utf-8")
    config = load_config(path)
    payload: dict[str, object] = {"ok": True, "config": str(path)}
    if destination is not None:
        document = mcp_servers_document(config)
        destination.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        payload["mcp_json"] = str(destination)
    print(json.dumps(payload))
    return 0


def _parse_arg(pair: str) -> tuple[str, JsonValue]:
    key, separator, raw = pair.partition("=")
    if separator != "=" or not key:
        raise ConfigError("arguments must be key=value")
    return key, _coerce(raw)


def _coerce(raw: str) -> JsonValue:
    if raw == "true":
        return True
    if raw == "false":
        return False
    if raw.isdigit() or (raw.startswith("-") and raw[1:].isdigit()):
        return int(raw)
    if "." in raw:
        try:
            return float(raw)
        except ValueError:
            return raw
    return raw


async def _online(args: argparse.Namespace) -> int:
    config = load_config(_config_path(args))
    runtime = resolve_runtime(config, os.environ)
    client = AutopilotClient(runtime)
    if args.command == "doctor":
        report = await client.doctor()
        print(report.model_dump_json())
        return 0 if report.ok else 1
    if args.command == "list-services":
        services = await client.list_services()
        body = {"ok": True, "services": [item.model_dump(mode="json") for item in services]}
        print(json.dumps(body))
        return 0
    if args.command == "call":
        if not isinstance(args.tool, str):
            raise ConfigError("tool is required")
        arguments = dict(_parse_arg(pair) for pair in args.arg)
        result = await client.call(args.tool, arguments)
        print(result.model_dump_json())
        return 0
    raise UpstreamError("command failed")


def _emit(code: str, message: str) -> None:
    print(json.dumps({"ok": False, "code": code, "message": redact(message)}), file=sys.stdout)


if __name__ == "__main__":
    raise SystemExit(main())

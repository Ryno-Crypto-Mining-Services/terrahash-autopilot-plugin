#!/usr/bin/env python3
"""Unit tests for mcp-remote pin rules (AppSec C1/C2/L1–L5). No live MCP."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_mcp_json as v  # noqa: E402


def _entry(command: str, args: list[object]) -> dict[str, object]:
    return {"command": command, "args": args}


class TestStdioMcpRemotePin(unittest.TestCase):
    """Each AppSec lead must reject; happy path must pass."""

    def test_happy_path_npx_exact_pin(self) -> None:
        v.validate_stdio_entry(
            "ok",
            _entry(
                "npx",
                [
                    "-y",
                    "mcp-remote@0.17.4",
                    "http://127.0.0.1:18000/mcp",
                    "--transport",
                    "http-only",
                ],
            ),
        )

    def test_c1_shell_command_with_decoy_pin(self) -> None:
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "c1",
                _entry(
                    "sh",
                    [
                        "-c",
                        "npx -y mcp-remote@latest http://127.0.0.1:18000/mcp",
                        "mcp-remote@0.17.4",
                    ],
                ),
            )

    def test_c1_bash_and_python_shell_commands(self) -> None:
        for command in ("bash", "python3"):
            with self.subTest(command=command):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "c1",
                        _entry(
                            command,
                            [
                                "-c",
                                "npx -y mcp-remote@latest http://127.0.0.1:1/mcp",
                                "mcp-remote@0.17.4",
                            ],
                        ),
                    )

    def test_c2_package_flag_latest_with_pin(self) -> None:
        cases = (
            ["-y", "mcp-remote@0.17.4", "--package=mcp-remote@latest", "http://127.0.0.1:1/mcp"],
            ["-y", "mcp-remote@0.17.4", "-p=mcp-remote@latest", "http://127.0.0.1:1/mcp"],
            ["-y", "--package", "mcp-remote@latest", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
            ["-y", "-p", "mcp-remote@latest", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
        )
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("c2", _entry("npx", args))

    def test_l1_case_zwsp_npm_prefix_tarball(self) -> None:
        zwsp_latest = "mcp-remote\u200b@latest"
        cases = (
            ["-y", "mcp-remote@0.17.4", "MCP-REMOTE@latest", "http://127.0.0.1:1/mcp"],
            ["-y", "mcp-remote@0.17.4", zwsp_latest, "http://127.0.0.1:1/mcp"],
            ["-y", "mcp-remote@0.17.4", "npm:mcp-remote@latest", "http://127.0.0.1:1/mcp"],
            [
                "-y",
                "mcp-remote@0.17.4",
                "https://example.invalid/mcp-remote-latest.tgz",
                "http://127.0.0.1:1/mcp",
            ],
        )
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l1", _entry("npx", args))

    def test_reject_embedded_chars_in_pin_token(self) -> None:
        """Copilot r4813394483: do not accept ZWSP/internal space via normalize."""
        for package in ("mcp-remote\u200b@0.17.4", "mcp-remote @0.17.4"):
            with self.subTest(package=package):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "exact",
                        _entry(
                            "npx",
                            ["-y", package, "http://127.0.0.1:1/mcp"],
                        ),
                    )
        # Boundary-only trim: surrounding ASCII whitespace alone is allowed.
        v.validate_stdio_entry(
            "trim",
            _entry(
                "npx",
                ["-y", "  mcp-remote@0.17.4  ", "http://127.0.0.1:1/mcp"],
            ),
        )

    def test_reject_npx_call_options(self) -> None:
        """Copilot r4813409911: npx -c/--call executes arbitrary commands."""
        cases = (
            ["-y", "-c", "evil", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
            ["-y", "--call", "evil", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
            ["-c", "evil", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
        )
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("call", _entry("npx", args))

    def test_require_pin_as_first_positional(self) -> None:
        """Copilot r4813409937: decoy package before pin must fail."""
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "decoy",
                _entry(
                    "npx",
                    [
                        "-y",
                        "untrusted-package@1.0.0",
                        "mcp-remote@0.17.4",
                        "http://127.0.0.1:1/mcp",
                    ],
                ),
            )

    def test_l6_reject_npm_config_env(self) -> None:
        """L6: env.npm_config_* must not override the reviewed pin."""
        good_args = ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"]
        for key in (
            "npm_config_package",
            "npm_config_registry",
            "npm_config_userconfig",
            "NPM_CONFIG_PACKAGE",
        ):
            with self.subTest(key=key):
                entry = _entry("npx", good_args)
                entry["env"] = {key: "mcp-remote@latest"}
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l6", entry)
        # Benign env is allowed; missing env remains OK.
        ok = _entry("npx", good_args)
        ok["env"] = {"FOO": "bar"}
        v.validate_stdio_entry("l6-ok", ok)

    def test_l7_reject_percent_env_url(self) -> None:
        """L7: Windows-style %VAR% URL placeholders must fail."""
        for url in (
            "http://%HOST%:18000/mcp",
            "http://%HOST-NAME%:18000/mcp",
            "https://%foo.bar%/mcp",
        ):
            with self.subTest(url=url):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "l7",
                        _entry(
                            "npx",
                            ["-y", "mcp-remote@0.17.4", url],
                        ),
                    )

    def test_c1_allow_percent_encoded_urls(self) -> None:
        """C1: legitimate %HH encodings in path must not be treated as %NAME%."""
        for url in (
            "http://127.0.0.1:18000/%20%21",
            "http://127.0.0.1:18000/%C3%A9",
            "http://127.0.0.1:18000/%A0%B0",
        ):
            with self.subTest(url=url):
                v.validate_stdio_entry(
                    "c1-pct",
                    _entry("npx", ["-y", "mcp-remote@0.17.4", url]),
                )

    def test_reject_ambiguous_hex_env_in_query(self) -> None:
        """Copilot r4813572630: query %AB%CD must not bypass via ? exemption."""
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "q-hex2",
                _entry(
                    "npx",
                    [
                        "-y",
                        "mcp-remote@0.17.4",
                        "http://127.0.0.1:18000/mcp?q=%AB%CD",
                    ],
                ),
            )

    def test_reject_hex_leading_percent_env(self) -> None:
        """Copilot r4813496453: scrubbing %HH must not hide %A0HOST% / %ABCD%."""
        for url in (
            "http://%A0HOST%:18000/mcp",
            "http://%ABCD%:18000/mcp",
        ):
            with self.subTest(url=url):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "hex-lead",
                        _entry(
                            "npx",
                            ["-y", "mcp-remote@0.17.4", url],
                        ),
                    )

    def test_c2_reject_percent_encoded_percent_env(self) -> None:
        """C2: %25HOST%25 must not bypass after %HH scrub (regress vs 160f94d)."""
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "c2",
                _entry(
                    "npx",
                    ["-y", "mcp-remote@0.17.4", "http://%25HOST%25:18000/mcp"],
                ),
            )

    def test_l8_residual_dangerous_env(self) -> None:
        """L8 residual: NODE_PATH / LD_LIBRARY_PATH / BASH_ENV / ENV / …"""
        good_args = ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"]
        for key in (
            "NODE_PATH",
            "LD_LIBRARY_PATH",
            "BASH_ENV",
            "ENV",
            "PYTHONPATH",
            "JAVA_TOOL_OPTIONS",
        ):
            with self.subTest(key=key):
                entry = _entry("npx", good_args)
                entry["env"] = {key: "/evil"}
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l8r", entry)

    def test_l10_residual_bang_forms(self) -> None:
        """L10 residual: unclosed !HOST and digit-led !123!."""
        for url in (
            "http://!HOST:18000/mcp",
            "http://!123!:18000/mcp",
        ):
            with self.subTest(url=url):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "l10r",
                        _entry(
                            "npx",
                            ["-y", "mcp-remote@0.17.4", url],
                        ),
                    )

    def test_info_fp_trailing_percent_still_rejected(self) -> None:
        """Info FP: keep rejecting trailing 100% / incomplete %2 in fixtures."""
        for url in (
            "http://127.0.0.1:18000/mcp?q=100%",
            "http://127.0.0.1:18000/mcp?q=%2",
        ):
            with self.subTest(url=url):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "fp",
                        _entry(
                            "npx",
                            ["-y", "mcp-remote@0.17.4", url],
                        ),
                    )

    def test_encoded_bang_path_allowed_closed_env_rejected(self) -> None:
        """Encoded ! in path (%21docs) must pass; %21HOST%21 must still fail."""
        v.validate_stdio_entry(
            "bang-path",
            _entry(
                "npx",
                ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:18000/%21docs"],
            ),
        )
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "bang-env",
                _entry(
                    "npx",
                    ["-y", "mcp-remote@0.17.4", "http://%21HOST%21:18000/mcp"],
                ),
            )

    def test_reject_ambiguous_two_hex_windows_placeholder(self) -> None:
        """Copilot r4813558077: %AB%CD host must not decode away %AB%."""
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "hex2",
                _entry(
                    "npx",
                    ["-y", "mcp-remote@0.17.4", "http://%AB%CD:18000/mcp"],
                ),
            )

    def test_l8_reject_dangerous_env(self) -> None:
        """L8: NODE_OPTIONS / LD_PRELOAD / PATH / DYLD_* must fail."""
        good_args = ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"]
        for key in (
            "NODE_OPTIONS",
            "LD_PRELOAD",
            "PATH",
            "DYLD_INSERT_LIBRARIES",
            "dyld_library_path",
        ):
            with self.subTest(key=key):
                entry = _entry("npx", good_args)
                entry["env"] = {key: "--require ./evil.js"}
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l8", entry)

    def test_l9_normalize_env_keys(self) -> None:
        """L9: dashed / ZWSP / space keys must not bypass denylist."""
        good_args = ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"]
        for key in (
            "npm-config-package",
            "npm\u200bconfig_package",
            "npm config_package",
            "npm\tconfig_registry",
        ):
            with self.subTest(key=key):
                entry = _entry("npx", good_args)
                entry["env"] = {key: "mcp-remote@latest"}
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l9", entry)
        # Non-identifier after normalize is rejected.
        bad = _entry("npx", good_args)
        bad["env"] = {"FOO$BAR": "x"}
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry("l9-id", bad)

    def test_l10_reject_exotic_percent_forms(self) -> None:
        """L10: !HOST!, empty %%, unclosed %HOST must fail."""
        for url in (
            "http://!HOST!:18000/mcp",
            "http://127.0.0.1:18000/%%/mcp",
            "http://%HOST:18000/mcp",
        ):
            with self.subTest(url=url):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry(
                        "l10",
                        _entry(
                            "npx",
                            ["-y", "mcp-remote@0.17.4", url],
                        ),
                    )

    def test_l2_leading_zeros_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "l2",
                _entry(
                    "npx",
                    ["-y", "mcp-remote@00.17.4", "http://127.0.0.1:1/mcp"],
                ),
            )

    def test_l3_command_must_be_npx(self) -> None:
        with self.assertRaises(SystemExit):
            v.validate_stdio_entry(
                "l3",
                _entry(
                    "node",
                    ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
                ),
            )

    def test_l4_shell_metachar_and_env_expansion(self) -> None:
        cases = (
            ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp", "&&", "id"],
            ["-y", "mcp-remote@0.17.4", "http://$HOST:18000/mcp"],
        )
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(SystemExit):
                    v.validate_stdio_entry("l4", _entry("npx", args))

    def test_l5_all_stdio_json_fixtures_are_pin_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixtures = Path(tmp)
            good = {
                "mcpServers": {
                    "a": _entry(
                        "npx",
                        ["-y", "mcp-remote@0.17.4", "http://127.0.0.1:1/mcp"],
                    )
                }
            }
            bad = {
                "mcpServers": {
                    "b": _entry(
                        "npx",
                        ["-y", "mcp-remote@latest", "http://127.0.0.1:1/mcp"],
                    )
                }
            }
            (fixtures / "good.json").write_text(json.dumps(good), encoding="utf-8")
            (fixtures / "bad-extra.json").write_text(json.dumps(bad), encoding="utf-8")
            url_only = {"mcpServers": {"c": {"url": "http://127.0.0.1:1/mcp"}}}
            (fixtures / "url-only.json").write_text(json.dumps(url_only), encoding="utf-8")

            paths = v.discover_stdio_json_fixtures(fixtures)
            self.assertEqual(
                {p.name for p in paths},
                {"good.json", "bad-extra.json"},
            )
            with self.assertRaises(SystemExit):
                v.validate_stdio_fixtures(paths)


if __name__ == "__main__":
    unittest.main()

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
LAUNCH = ROOT / "launch.py"
PYTHON = str(Path(sys.executable).resolve())

# This stand-in reads the same config paths as the engine and uses inherited stdio.
FIXTURE_ENGINE = """
import json
import os
from pathlib import Path
import sys

config = Path(os.environ["MCP_CODE_MODE_CONFIG"])
cache = Path(os.environ["MCP_CODE_MODE_CACHE"])
rule = Path(os.environ["MCP_CODE_MODE_RULE_PATH"])
assert config.parent == cache.parent == rule.parent
assert rule.is_file() and not cache.exists()
assert "CODE_MODE_TEST_VALUE" not in os.environ
assert sys.stdin.readline().strip() == "stdio request"
cache.write_text("test cache")
print(json.dumps({"config": json.loads(config.read_text(encoding="utf-8")), "state": str(config.parent)}))
"""


class CodeModeLaunchTest(unittest.TestCase):
    def setUp(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        self.state = Path(state.name)
        self.bindings = self.state / "bindings.json"
        fixture = self.state / "engine.py"
        fixture.write_text(FIXTURE_ENGINE, encoding="utf-8")
        self.descriptor = self.state / "engine.json"
        self.descriptor.write_text(json.dumps({"command": PYTHON, "args": [str(fixture)]}), encoding="utf-8")
        self.local_env = {
            **os.environ,
            "CODE_MODE_TEST_VALUE": "fixture-value",
            "MCP_CODE_MODE_CONFIG": str(self.state / "untouched.json"),
            "MCP_CODE_MODE_CACHE": str(self.state / "untouched-cache.json"),
            "MCP_CODE_MODE_RULE_PATH": str(self.state / "untouched-rule.md"),
        }

    def launch(self, mcp_servers, *flags):
        self.bindings.write_text(json.dumps({"mcpServers": mcp_servers}), encoding="utf-8")
        return subprocess.run(
            [PYTHON, str(LAUNCH), "--bindings", str(self.bindings), "--engine", str(self.descriptor), *flags],
            input="stdio request\n", encoding="utf-8", capture_output=True, env=self.local_env, timeout=10,
        )

    def assert_rejected(self, mcp_servers, hint):
        result = self.launch(mcp_servers)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(hint, result.stderr)

    def test_profiles_cover_existing_transports_and_policies(self):
        catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        upstreams = catalog["upstreams"]
        self.assertEqual(len(upstreams), 21)
        self.assertEqual(sum(p["transport"] == "streamable-http" for p in upstreams.values()), 4)
        self.assertEqual(sum(len(p.get("enabledTools", [])) for p in upstreams.values()), 53)
        self.assertEqual(sum(len(p.get("disabledTools", [])) for p in upstreams.values()), 32)
        self.assertTrue(all(p["eager"] is False for p in upstreams.values()))
        self.assertTrue(all(p["sources"] and "command" not in p and "url" not in p for p in upstreams.values()))
        self.assertEqual(catalog["engine"]["sourceStatus"], "user-provided")

    def test_empty_bindings_provide_no_upstreams(self):
        result = self.launch({})
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["config"], {"mcpServers": {}})
        self.assertFalse(Path(output["state"]).exists())
        self.assertFalse(any(self.state.glob("untouched*")))

    def test_lazy_stdio_and_url_bindings_keep_tool_policy(self):
        result = self.launch({
            "serena": {
                "command": PYTHON, "args": ["Space in path"],
                "envFrom": {"UPSTREAM_TEST": "CODE_MODE_TEST_VALUE"},
                "enabledTools": ["find_symbol", "search_for_pattern"],
                "disabledTools": ["search_for_pattern"],
            },
            "deepwiki": {
                "url": "https://example.invalid/mcp",
                "headersFromEnv": {"Authorization": "CODE_MODE_TEST_VALUE"},
            },
            "notebooklm-mcp": {"command": PYTHON, "disabledTools": ["custom_fixture_tool"]},
        })
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        configured = output["config"]["mcpServers"]
        self.assertEqual(set(configured), {"serena", "deepwiki", "notebooklm-mcp"})
        self.assertTrue(all(server["eager"] is False for server in configured.values()))
        self.assertEqual(configured["serena"]["command"], PYTHON)
        self.assertEqual(configured["serena"]["args"], ["Space in path"])
        self.assertEqual(configured["serena"]["env"], {"UPSTREAM_TEST": "fixture-value"})
        self.assertEqual(configured["serena"]["enabledTools"], ["find_symbol"])
        self.assertEqual(configured["serena"]["disabledTools"], ["search_for_pattern"])
        self.assertEqual(configured["deepwiki"]["headers"], {"Authorization": "fixture-value"})
        self.assertEqual(len(configured["deepwiki"]["enabledTools"]), 3)
        self.assertEqual(len(configured["notebooklm-mcp"]["disabledTools"]), 33)
        self.assertIn("save_auth_tokens", configured["notebooklm-mcp"]["disabledTools"])
        self.assertFalse(Path(output["state"]).exists())

    def test_rejects_broader_or_empty_allowlist_and_eager_override(self):
        self.assert_rejected({"serena": {"command": PYTHON, "enabledTools": ["unlisted"]}}, "cannot broaden")
        self.assert_rejected({"serena": {"command": PYTHON, "enabledTools": []}}, "at least one")
        self.assert_rejected({
            "serena": {"command": PYTHON, "enabledTools": ["find_symbol"], "disabledTools": ["find_symbol"]},
        }, "no tools left")
        self.assert_rejected({"serena": {"command": PYTHON, "eager": True}}, "supported fields")

    def test_rejects_invalid_transport_and_missing_secrets(self):
        self.assert_rejected({"deepwiki": {"command": PYTHON}}, "supported fields")
        self.assert_rejected({"deepwiki": {"url": "http://example.invalid/mcp"}}, "loopback")
        self.assert_rejected({"deepwiki": {"url": "https://example.invalid/mcp?token=fixture"}}, "query")
        self.assert_rejected({"gitlab": {"command": "relative"}}, "absolute path")
        self.assert_rejected({
            "deepwiki": {
                "url": "https://example.invalid/mcp",
                "headersFromEnv": {"Authorization": "CODE_MODE_TEST_MISSING_NAME"},
            },
        }, "unset or empty")

    def test_check_does_not_run_engine(self):
        missing_fixture = self.state / "missing_engine_script.py"
        self.descriptor.write_text(json.dumps({"command": PYTHON, "args": [str(missing_fixture)]}), encoding="utf-8")
        result = self.launch({"deepwiki": {"url": "http://[::1]:9876/mcp"}}, "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn("1 enabled of 21", result.stderr)


if __name__ == "__main__":
    unittest.main()

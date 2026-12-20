from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

import sources
import stack


ROOT = stack.ROOT


class ProfileTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.temp = Path(temporary.name).resolve()
        self.home = self.temp / "новый профиль"
        self.shared = self.temp / "shared"
        self.local = self.temp / "local.json"

    def run_stack(self, action, *options, status=0):
        args = [action, "--home", str(self.home)]
        if action != "refs":
            args += ["--shared-skills", str(self.shared)]
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            actual = stack.main(args + list(options))
        self.assertEqual(actual, status, output.getvalue())
        return output.getvalue()

    def config(self, file="config.toml"):
        return tomllib.loads((self.home / file).read_text(encoding="utf-8"))

    def test_new_profile_is_offline_and_existing_data_is_preserved(self):
        with patch("stack.urlopen", side_effect=AssertionError), patch("stack.subprocess.run", side_effect=AssertionError):
            self.run_stack("install", "--dry-run")
            self.assertFalse(self.home.exists())
            self.run_stack("install")
            self.run_stack("check")
        cfg = self.config()
        self.assertEqual(cfg["model_reasoning_effort"], "persistent")
        self.assertTrue(all(cfg["memories"].values()))
        self.assertEqual(cfg["agents"]["max_depth"], 1)
        self.assertFalse(cfg["sandbox_workspace_write"]["network_access"])
        self.assertEqual(cfg["shell_environment_policy"], {"inherit": "core"})
        self.assertTrue({"projects", "hooks", "plugins", "mcp_servers", "apps"}.isdisjoint(cfg))
        self.assertFalse((self.home / "hooks.json").exists())
        self.assertEqual(len(cfg["skills"]["config"]), 11)
        self.assertFalse(self.config("gitlab.config.toml")["mcp_servers"]["gitlab"]["enabled"])
        inbox = self.config("notebook.config.toml")["mcp_servers"]["notebooklm-mcp"]["env"]["NOTEBOOKLM_ALLOWED_FILE_DIRS"]
        self.assertEqual(Path(inbox), self.home / "notebook-inbox")
        self.assertTrue(Path(inbox).is_dir())
        (self.home / "notes.md").write_text("local notes")
        self.run_stack("check")
        cfg_file = self.home / "config.toml"
        cfg_file.write_text("changed by the operator")
        self.run_stack("install", status=2)
        report = self.run_stack("check", status=2)
        self.assertIn("config.toml", report)
        self.assertNotIn("changed by the operator", report)
        self.assertEqual(cfg_file.read_text(), "changed by the operator")

    def test_local_path_is_data_and_never_part_of_skill_shell_code(self):
        self.home = self.temp / "profile-$STACK_HOME_NAME"
        self.run_stack("install")
        for path in (self.home / "skills").glob("*/SKILL.md"):
            self.assertNotIn("$STACK_HOME_NAME", path.read_text(encoding="utf-8"), path.name)
        path = self.config("notebook.config.toml")["mcp_servers"]["notebooklm-mcp"]["env"]["NOTEBOOKLM_ALLOWED_FILE_DIRS"]
        self.assertEqual(Path(path), self.home / "notebook-inbox")

    def test_install_rejects_checkout_and_missing_parent(self):
        self.home = ROOT / "generated-user-state"
        self.run_stack("install", status=2)
        self.home = self.temp / "missing" / "new"
        self.run_stack("install", status=2)
        self.assertFalse(self.home.parent.exists())

    def test_matching_shared_skill_is_suppressed_only_for_this_profile(self):
        for name in ("team-mode", "unrelated"):
            path = self.shared / name / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("original")
        self.run_stack("install")
        paths = {Path(item["path"]) for item in self.config()["skills"]["config"] if not item["enabled"]}
        self.assertIn(self.shared / "team-mode/SKILL.md", paths)
        self.assertNotIn(self.home / "skills/team-mode/SKILL.md", paths)
        self.assertNotIn(self.shared / "unrelated/SKILL.md", paths)
        self.assertEqual((self.shared / "team-mode/SKILL.md").read_text(), "original")
        self.assertTrue((self.home / "skills/team-mode/SKILL.md").is_file())

    def test_private_options_do_not_store_credentials_or_execute_adapters(self):
        node = self.temp / ("node.exe" if os.name == "nt" else "node")
        entry = self.temp / "chrome-devtools-mcp.js"
        adapter = self.temp / "adapter.py"
        for path in (node, entry, adapter):
            path.write_text("raise SystemExit(99)")
        engine, bindings = self.temp / "engine.json", self.temp / "bindings.json"
        engine.write_text(json.dumps({"command": sys.executable, "args": [str(adapter)]}))
        bindings.write_text(json.dumps({"mcpServers": {"deepwiki": {"url": "https://example.invalid/mcp"}}}))
        opts = {
            "context7": "env",
            "gitlab": "https://gitlab.example.org/api/v4/mcp",
            "chrome-devtools": {"node": str(node), "entry": str(entry)},
            "jev-workflow": {"adapter": str(adapter)},
            "code-mode": {"engine": str(engine), "bindings": str(bindings), "env_vars": ["MY_CREDENTIAL"]},
        }
        self.local.write_text(json.dumps(opts))
        flags = ["--network", "--inherit-all", "--local", str(self.local)]
        with patch.dict(os.environ, {"CONTEXT7_API_KEY": "transient-demo-value"}):
            self.run_stack("install", *flags)
            self.run_stack("check", *flags)
        cfg = self.config()
        self.assertTrue(cfg["sandbox_workspace_write"]["network_access"])
        self.assertEqual(cfg["shell_environment_policy"]["inherit"], "all")
        servers = cfg["mcp_servers"]
        self.assertEqual(set(servers), set(opts) - {"gitlab"})
        self.assertNotIn("transient-demo-value", str(cfg))
        self.assertEqual(servers["context7"]["env_http_headers"]["CONTEXT7_API_KEY"], "CONTEXT7_API_KEY")
        self.assertIn("--isolated", servers["chrome-devtools"]["args"])
        self.assertEqual(servers["code-mode"]["tools"]["execute_code"]["approval_mode"], "prompt")
        self.assertEqual(servers["code-mode"]["env_vars"], ["MY_CREDENTIAL"])
        self.assertTrue(self.config("gitlab.config.toml")["mcp_servers"]["gitlab"]["enabled"])
        self.assertFalse((self.home / "engine.json").exists())

    def test_unsafe_local_configuration_is_rejected_without_printing_values(self):
        for data in [
            '{"context7":"public","context7":"env"}', "null", '{"context7":"private-value"}',
            '{"password":"private-value"}', '{"gitlab":"https://user:private-value@example.org/api/v4/mcp"}',
            '{"gitlab":"https://example.org/api/v4/mcp?token=private-value"}',
            '{"code-mode":{"token":"private-value"}}', '{"jev-workflow":{"adapter":"relative.py"}}',
        ]:
            with self.subTest(case=data):
                self.local.write_text(data)
                report = self.run_stack("install", "--local", str(self.local), status=2)
                self.assertNotIn("private-value", report)
                self.assertFalse(self.home.exists())
        self.run_stack("install", "--local", str(ROOT / "catalog/skills.json"), status=2)

    def test_reference_hashes_and_no_write_on_failure(self):
        self.run_stack("install")
        data = b"# Sample\n"
        directory = self.home / "stack/references/team-mode"
        fake = [(Path("team-mode/SKILL.md"), "https://example.invalid/", sha256(data).hexdigest())]
        with patch("stack.ref_plan", return_value=fake):
            with patch("stack.urlopen", return_value=BytesIO(b"unexpected data")):
                self.run_stack("refs", "--name", "team-mode", status=2)
                self.assertFalse(directory.exists())
            with patch("stack.urlopen", return_value=BytesIO(data)):
                self.run_stack("refs", "--name", "team-mode")
            self.assertEqual((directory / "SKILL.md").read_bytes(), data)
            with patch("stack.urlopen", side_effect=AssertionError):
                self.run_stack("refs", "--name", "team-mode", "--verify")
                self.run_stack("refs", "--name", "team-mode")
                (directory / "SKILL.md").write_text("edited")
                self.run_stack("refs", "--name", "team-mode", status=2)
                self.assertEqual((directory / "SKILL.md").read_text(), "edited")
        self.run_stack("refs", "--name", "../unknown", status=2)

    def test_linked_profile_is_rejected(self):
        real = self.temp / "other"
        real.mkdir()
        try:
            self.home.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest("local environment cannot create directory symlinks")
        self.run_stack("install", status=2)
        self.run_stack("check", status=2)
        self.assertEqual(list(real.iterdir()), [])


class CatalogTest(unittest.TestCase):
    def test_inventory_and_invocation_modes(self):
        profile = ROOT / "profile"
        self.assertEqual(len(list(profile.glob("*.config.toml"))), 14)
        agents = list((profile / "agents").glob("*.toml"))
        self.assertEqual(len(agents), 28)
        for path in agents:
            role = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(role["name"], path.stem)
            self.assertTrue(role["developer_instructions"])
        skills = sources.read("skills")
        self.assertEqual(set(skills), {p.parent.name for p in (profile / "skills").glob("*/SKILL.md")})
        self.assertEqual([sum(v["mode"] == mode for v in skills.values()) for mode in ("auto", "explicit", "disabled")],
                         [14, 26, 11])
        for name, skill in skills.items():
            directory = profile / "skills" / name
            content = (directory / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"\nname: {name}\n", content)
            if skill["mode"] != "auto":
                self.assertIn("allow_implicit_invocation: false",
                              (directory / "agents/openai.yaml").read_text(encoding="utf-8"))
            if "reference" in skill:
                self.assertIn(skill["reference"], sources.read("references"))
        managed = sources.read("managed-skills")
        self.assertEqual(len(managed["codex-system"]), 6)
        self.assertEqual(sum(map(len, managed.values())), 137)
        plugins = sources.read("plugins")
        self.assertEqual(len({(p["name"], p["market"]) for p in plugins}), 47)
        self.assertEqual(sum(p["enabled"] for p in plugins), 40)
        self.assertEqual(sum(p["method"] == "private-slot" for p in plugins), 7)
        for p in plugins:
            if p["method"] == "private-slot":
                self.assertFalse(p["source"])
                self.assertRegex(p["name"], r"^(finance|git-service|messaging|travel)-[12]$")
            else:
                self.assertTrue(p["source"].startswith("https://"))
        self.assertLessEqual(set(managed) - {"codex-system"}, {p["name"] for p in plugins if p["enabled"]})
        self.assertEqual(sum(p["scope"] == "direct" for p in sources.read("mcp").values()), 5)
        self.assertEqual(len(sources.read("mcp")), 9)
        self.assertEqual(sources.document(), sources.OUTPUT.read_text(encoding="utf-8"))

    def test_all_reference_paths_are_immutable_markdown(self):
        github = sources.read("github")["sources"]
        references = sources.read("references")
        all_names = set()
        for name, info in references.items():
            for path, url, digest in stack.ref_plan(name, info, github):
                self.assertNotIn(path, all_names)
                all_names.add(path)
                self.assertFalse(path.is_absolute())
                self.assertRegex(url, r"^https://raw\.githubusercontent\.com/[\w.-]+/[\w.-]+/[a-f0-9]{40}/.+\.md$")
                self.assertRegex(digest, r"^[a-f0-9]{64}$")
        self.assertEqual((len(references), len(all_names)), (42, 181))
        for unsafe in ("../file.md", "/absolute.md", "sub/file.py", "C:/file.md", "file.md:stream"):
            ref = {"source": "codex", "entry": unsafe, "docs": {unsafe: "a" * 64}}
            with self.assertRaises(stack.Invalid):
                list(stack.ref_plan("sample", ref, github))

    def test_code_mode_source_classification_and_packages(self):
        catalog = stack.read(stack.MODE / "catalog.json")
        self.assertEqual(len(catalog["upstreams"]), 21)
        packages = sources.read("packages")
        all_urls = {repo["url"] for repo in sources.read("github")["sources"].values()}
        for name, item in catalog["upstreams"].items():
            if "package" in item:
                self.assertEqual(item["observedVersion"], packages[item["package"]]["observedVersion"])
            kinds = {source["kind"] for source in item["sources"]}
            self.assertIn("dependency" if name == "duckdb" else "adapter", kinds)
            for source in item["sources"]:
                if source["url"].startswith("https://github.com/"):
                    self.assertIn(source["url"], all_urls)
        self.assertEqual(catalog["upstreams"]["duckdb"]["adapterStatus"], "user-provided")

    def test_adapter_pins_and_local_edit_bounds(self):
        directory = ROOT / "integrations/tokeneconomizer"
        te = runpy.run_path(str(directory / "materialize.py"))
        delta = (directory / "windows-codex-changes.json").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(te["CHANGES_SHA256"], sha256(delta).hexdigest())
        self.assertEqual(te["apply_edits"](b"one\ntwo\n", [[2, 1, ["three"]]]), b"one\nthree\n")
        for edits in ([[0, 1, []]], [[1, 3, []]], [[1, 1, [5]]]):
            with self.assertRaises(ValueError):
                te["apply_edits"](b"one\n", edits)
        lock = stack.read(ROOT / "integrations/structural/package-lock.json")
        for name in ("typescript", "typescript-language-server"):
            item = lock["packages"]["node_modules/" + name]
            self.assertEqual(item["version"], sources.read("packages")[name]["observedVersion"])
            self.assertTrue(item["integrity"].startswith("sha512-"))

    def test_plugin_audit_redacts_unlisted_connections_and_finds_duplicates(self):
        entries = [dict(name=p["name"], marketplaceName=p.get("portableMarket", p["market"]),
                        version=p.get("observedVersion"), enabled=True) for p in sources.read("plugins")
                   if p["enabled"] and p["method"] not in {"directory", "private-slot"}]
        entries.append(dict(name="private-record", marketplaceName="unlisted", enabled=True))
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(sources.compare_plugins({"installed": entries}), 0)
            entries.append(dict(name="tokeneconomizer", marketplaceName="tokeneconomizer", enabled=True))
            self.assertEqual(sources.compare_plugins({"installed": entries}), 1)
        self.assertIn("unexpected activation", output.getvalue())
        self.assertNotIn("private-record", output.getvalue())
        with self.assertRaises(ValueError):
            sources.compare_plugins({})

    def test_update_probe_reports_branch_change_without_writing(self):
        head = "b" * 40
        result = subprocess.CompletedProcess([], 0, stdout=f"ref: refs/heads/new\tHEAD\n{head}\tHEAD\n")
        with patch("sources.subprocess.run", return_value=result) as run:
            name, old, new = sources.probe(("github/codex", sources.read("github")["sources"]["codex"]))
        self.assertNotEqual(old, new)
        self.assertEqual(new, "new@" + head)
        self.assertIn("ls-remote", run.call_args.args[0])
        options = run.call_args.kwargs
        self.assertNotEqual(options["cwd"], ROOT.parent)
        self.assertEqual(Path(options["env"]["GIT_CEILING_DIRECTORIES"]), Path(options["cwd"]).parent)
        self.assertEqual(options["env"]["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertEqual(options["env"]["GIT_CONFIG_NOSYSTEM"], "1")


if __name__ == "__main__":
    unittest.main()

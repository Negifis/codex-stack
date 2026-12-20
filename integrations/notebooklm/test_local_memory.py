import concurrent.futures
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import local_memory


SOURCE = Path(__file__).with_name("local_memory.py").resolve()


class LocalMemoryTest(unittest.TestCase):
    def setUp(self):
        # Windows sandbox temp paths can contain a literal "!" (cmd expansion).
        # Keep production path validation intact and use a safe fixture root.
        use_checkout = os.name == "nt" and any(c in tempfile.gettempdir() for c in '%!"')
        temporary = tempfile.TemporaryDirectory(prefix=".hook-test-", dir=Path.cwd() if use_checkout else None)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.profile = self.root / "user's profile & spaces $literal"
        self.project = self.root / "project"
        self.project.mkdir()
        self.script = self.profile / "notebooklm-local" / "local_memory.py"
        self.database = self.script.with_name("memory.sqlite3")
        self.run_cli("install", "--profile", self.profile, script=SOURCE)

    def run_cli(self, *args, script=None, cwd=None, input_bytes=None, expected=0):
        completed = subprocess.run(
            [sys.executable, "-I", str(script or self.script), *map(str, args)],
            cwd=cwd or self.project,
            input=input_bytes,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(completed.returncode, expected, completed.stderr.decode(errors="replace"))
        return completed.stdout.decode("utf-8")

    def register(self, project=None, *options):
        self.run_cli("register", project or self.project, *options)

    def hook(self, event, *, cwd=None, **fields):
        event_name = local_memory.EVENTS[event]
        payload = {"hook_event_name": event_name, "cwd": str(cwd or self.project), **fields}
        return json.loads(self.run_cli(event, input_bytes=json.dumps(payload).encode("utf-8")))

    def stop(self, message, *, cwd=None, active=False, **fields):
        return self.hook("stop", cwd=cwd, stop_hook_active=active,
                         last_assistant_message=message, **fields)

    def recall(self, query, cwd=None):
        return json.loads(self.run_cli("recall", query, cwd=cwd))

    @unittest.skipUnless(os.name == "nt", "Windows shell expansion")
    def test_expanding_paths_are_rejected_before_registration(self):
        for component in ("unsafe!", "unsafe%TEMP%"):
            target = self.root / component
            self.run_cli("install", "--profile", target, script=SOURCE, expected=1)
            self.assertFalse(target.exists())

    def test_existing_hooks_are_untouched(self):
        existing = self.root / "existing"
        existing.mkdir()
        hooks = existing / "hooks.json"
        before = b'\xef\xbb\xbf{"hooks":{"Stop":[]}}\r\n'
        hooks.write_bytes(before)
        self.run_cli("install", "--profile", existing, script=SOURCE, expected=1)
        self.assertEqual(hooks.read_bytes(), before)
        self.assertEqual(list(existing.iterdir()), [hooks])

    def test_generated_command_runs_in_native_hook_shell(self):
        self.register()
        nested = self.project / "Проект"
        nested.mkdir()
        note = "shell receipt — Проверка UTF-8"
        hooks = json.loads((self.profile / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(hooks), {"SessionStart", "Stop"})
        for event, fields in [
            ("SessionStart", {"source": "startup"}),
            ("Stop", {"stop_hook_active": False, "last_assistant_message": "[memory-capsule] " + note}),
        ]:
            handler = hooks[event][0]["hooks"][0]
            command = handler["command"]
            if os.name == "nt":
                shell = os.environ.get("ComSpec", "cmd.exe")
                windows = handler["commandWindows"]
                shells = [f'"{shell}" /d /s /c "{command}"']
                for executable in ("pwsh.exe", "powershell.exe"):
                    ps = [executable, "-NoProfile", "-NonInteractive", "-Command"]
                    shells += [[*ps, windows], [*ps, "[Console]::In.ReadLine() | " + windows]]
            else:
                shells = [["/bin/sh", "-c", command]]
            payload = {"hook_event_name": event, "cwd": str(nested), **fields}
            for index, argv in enumerate(shells):
                if event == "Stop":
                    payload["last_assistant_message"] = f"[memory-capsule] {note} {index}"
                result = subprocess.run(argv, cwd=nested, input=(json.dumps(payload, ensure_ascii=False) + "\n").encode(),
                                        capture_output=True, timeout=8)
                route = f"{event} via {argv[0] if isinstance(argv, list) else 'cmd.exe'}, case {index}"
                self.assertEqual(result.returncode, 0, route + ": " + result.stderr.decode(errors="replace"))
                output = json.loads(result.stdout)
                if event == "SessionStart":
                    self.assertIn("recall", output["hookSpecificOutput"]["additionalContext"], route)
                else:
                    self.assertEqual(output, {})
        self.assertCountEqual([item["capsule"] for item in self.recall("receipt")],
                              [f"{note} {index}" for index in range(len(shells))])

    @unittest.skipUnless(os.name == "nt", "Windows PowerShell input encoding")
    def test_utf8_console_pipeline_keeps_unicode_receipts(self):
        self.register()
        config = json.loads((self.profile / "hooks.json").read_text(encoding="utf-8"))
        command = config["hooks"]["Stop"][0]["hooks"][0]["commandWindows"]
        for executable in ("powershell.exe", "pwsh.exe"):
            with self.subTest(shell=executable):
                note = f"receipt {executable} — Пример 日本語 😀"
                payload = {"hook_event_name": "Stop", "stop_hook_active": False, "cwd": str(self.project),
                           "last_assistant_message": "[memory-capsule] " + note}
                script = ("[Console]::InputEncoding = [Text.Encoding]::GetEncoding(65001)\n"
                          "[Console]::In.ReadLine() | " + command)
                result = subprocess.run(
                    [executable, "-NoProfile", "-NonInteractive", "-Command", script],
                    input=(json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"),
                    cwd=self.project, creationflags=subprocess.CREATE_NO_WINDOW,
                    capture_output=True, timeout=8, check=True,
                )
                self.assertEqual(json.loads(result.stdout), {})
                self.assertIn(note, [item["capsule"] for item in self.recall("receipt")])

    def test_clean_profile_is_inert_and_does_not_create_state(self):
        self.assertEqual(self.stop("[memory-capsule] no registration"), {})
        self.assertEqual(self.hook("session-start", source="startup")["hookSpecificOutput"]["additionalContext"], "")
        self.assertFalse(self.database.exists())

    def test_startup_card_and_quiet_resume_or_compaction(self):
        self.register()
        for source in ("startup", "clear", "resume", "compact", "fork"):
            result = self.hook("session-start", source=source)["hookSpecificOutput"]
            self.assertEqual(result["hookEventName"], "SessionStart")
            self.assertEqual(bool(result["additionalContext"]), source in {"startup", "clear"})

    def test_stop_keeps_only_last_marked_line_without_transcript(self):
        self.register()
        transcript = self.root / "transcript.jsonl"
        transcript.write_text("synthetic transcript content", encoding="utf-8")
        message = "Synthetic private prose.\n\n[memory-capsule] Проверена сборка виджета.\n"
        self.assertEqual(self.stop(message, transcript_path=str(transcript)), {})
        self.assertEqual([item["capsule"] for item in self.recall("виджета")], ["Проверена сборка виджета."])
        self.assertEqual(self.recall("private transcript"), [])
        self.assertEqual(transcript.read_text(encoding="utf-8"), "synthetic transcript content")

    def test_nested_and_unregistered_projects_do_not_share_capsules(self):
        self.register()
        nested = self.project / "nested"
        nested.mkdir()
        self.register(nested)
        external = self.root / "elsewhere"
        external.mkdir()
        self.stop("[memory-capsule] sample parent")
        self.stop("[memory-capsule] sample nested", cwd=nested)
        self.stop("[memory-capsule] sample outside", cwd=external)
        self.assertEqual([item["capsule"] for item in self.recall("sample")], ["sample parent"])
        self.assertEqual([item["capsule"] for item in self.recall("sample", cwd=nested)], ["sample nested"])
        self.run_cli("recall", "sample", cwd=external, expected=1)
        self.run_cli("disable", nested)
        self.stop("[memory-capsule] sample disabled", cwd=nested)
        self.run_cli("recall", "sample", cwd=nested, expected=1)
        self.register(nested)
        self.assertEqual([item["capsule"] for item in self.recall("sample", cwd=nested)], ["sample nested"])

    def test_stop_ignores_unmarked_active_sensitive_and_oversized_messages(self):
        self.register()
        for message in (
            "ordinary text",
            "[memory-capsule] skip followed by prose\nordinary text",
            "[memory-capsule] skip password=example",
            "[memory-capsule] skip " + "x" * 600,
            "[memory-capsule] skip\ud800",
        ):
            self.assertEqual(self.stop(message), {})
        self.assertEqual(self.stop("[memory-capsule] skip active", active=True), {})
        self.assertEqual(self.recall("ordinary skip"), [])

    def test_gate_receipts_require_separate_project_opt_in(self):
        self.register()
        self.stop("[gate] verified: synthetic fixture")
        self.assertEqual(self.recall("fixture"), [])
        self.register(self.project, "--gate-receipts")
        self.stop("[gate] verified: synthetic fixture")
        self.assertEqual(self.recall("fixture")[0]["capsule"], "[gate] verified: synthetic fixture")

    def test_parallel_stop_writes_are_deduplicated_and_kept(self):
        self.register()
        messages = ["[memory-capsule] sample alpha"] * 4 + ["[memory-capsule] sample beta"] * 4
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            self.assertEqual(list(executor.map(self.stop, messages)), [{}] * 8)
        self.assertEqual({item["capsule"] for item in self.recall("sample")}, {"sample alpha", "sample beta"})
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM capsules").fetchone()[0], 2)

    def test_storage_and_search_are_bounded(self):
        self.register()
        with closing(sqlite3.connect(self.database)) as connection, connection:
            project = os.path.normcase(str(self.project.resolve()))
            for index in range(local_memory.PROJECT_LIMIT + 2):
                local_memory.save_capsule(connection, project, f"sample row{index}")
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM capsules").fetchone()[0], 200)
        self.assertEqual(self.recall("row0"), [])
        self.assertEqual(len(self.recall("sample")), 5)
        self.assertEqual(self.recall("sample row70")[0]["capsule"], "sample row70")

    def test_invalid_input_and_corruption_fail_open_without_reinitializing(self):
        self.register()
        for raw in (b"", b"[]", b"\xff", b"{" * (local_memory.INPUT_LIMIT + 1)):
            self.assertEqual(self.run_cli("stop", input_bytes=raw), "{}\n")
        for payload in [
            {"cwd": str(self.project), "hook_event_name": "SessionStart"},
            {"cwd": "relative", "hook_event_name": "Stop"},
        ]:
            payload.update(stop_hook_active=False, last_assistant_message="[memory-capsule] skip")
            self.assertEqual(self.run_cli("stop", input_bytes=json.dumps(payload).encode()), "{}\n")
        self.assertEqual(self.recall("skip"), [])
        self.database.write_bytes(b"synthetic corrupt database")
        self.assertEqual(self.stop("[memory-capsule] skip"), {})
        self.assertEqual(self.database.read_bytes(), b"synthetic corrupt database")


if __name__ == "__main__":
    unittest.main()

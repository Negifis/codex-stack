#!/usr/bin/env python3
"""Check a newly built TokenEconomizer marketplace in an isolated PowerShell process."""

import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import time


EVENTS = ("SessionStart", "UserPromptSubmit", "Stop", "SessionEnd")
SESSION = "00000000-0000-4000-8000-000000000001"


def invoke(shell: str, command: str, payload: bytes, root: Path,
           env: dict[str, str], pipeline: bool, utf8_console: bool) -> subprocess.CompletedProcess:
    if pipeline:
        # Codex 0.179.0 EnvironmentCommandExecutor, with stdin left open.
        command = (
            "$global:LASTEXITCODE = 0\n"
            f"[Console]::In.ReadLine() | {command}\n"
            "if ($?) { exit 0 }\n"
            "if ($LASTEXITCODE) { exit $LASTEXITCODE }\n"
            "exit 1"
        )
    # Match Codex's command_runner.rs on Windows, even in a headless CI job.
    flags = subprocess.CREATE_NO_WINDOW
    if utf8_console:
        # A separate, invisible process keeps this code page change local to the test.
        command = "[Console]::InputEncoding = [System.Text.Encoding]::GetEncoding(65001)\n" + command
    ready = "[Console]::Error.WriteLine('SHELL_READY')\n"
    args = [shell, "-NoProfile", "-NonInteractive", "-Command", ready + command]
    if not pipeline:
        try:
            return subprocess.run(args, cwd=root, env=env, input=payload, capture_output=True,
                                  timeout=20, creationflags=flags)
        except subprocess.TimeoutExpired as failure:
            started = b"SHELL_READY" in (failure.stderr or b"")
            state = Path(env["TOKENECONOMIZER_HOME"])
            raise RuntimeError(f"Timed out: shell ready={started}, state created={state.exists()}, "
                               f"session saved={any(state.rglob('sessions/*.json'))}") from None
    with subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, creationflags=flags) as process:
        try:
            process.stdin.write(payload)
            process.stdin.flush()
            status = process.wait(timeout=20)
            return subprocess.CompletedProcess(args, status, process.stdout.read(), process.stderr.read())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)


def message(event: str, root: Path, transcript: Path) -> bytes:
    payload = {"hook_event_name": event, "cwd": str(root), "transcript_path": str(transcript),
               "session_id": SESSION, "source": "startup", "prompt": "Пример é 日本語 😀"}
    return (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")


def exercise(shell: str, commands: dict[str, str], sandbox: Path, plugin: Path,
             pipeline: bool, utf8_console: bool) -> None:
    keys = {"SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT",
            "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432", "PROGRAMDATA",
            "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS"}
    env = {key: value for key, value in os.environ.items() if key.upper() in keys}
    system = Path(os.environ["SystemRoot"])
    search = [Path(shell).parent, Path(sys.executable).parent, system / "System32", system]
    if git := shutil.which("git.exe"):
        search.append(Path(git).parent)
    env["PATH"] = os.pathsep.join(map(str, search))
    # Never inherit a profile-specific module path from the interactive user.
    modules = Path(shell).parent / "Modules"
    if modules.is_dir():
        env["PSModulePath"] = str(modules)
    home = sandbox / "user"
    app_data = home / "AppData"
    local, roaming, temp = app_data / "Local", app_data / "Roaming", sandbox / "tmp"
    for path in (local, roaming, temp):
        path.mkdir(parents=True)
    env.update(HOME=str(home), USERPROFILE=str(home), HOMEDRIVE=home.drive,
               HOMEPATH=str(home)[len(home.drive):], APPDATA=str(roaming), LOCALAPPDATA=str(local),
               TEMP=str(temp), TMP=str(temp))
    root = sandbox / "Рабочий каталог"
    root.mkdir()
    state = sandbox / "state"
    transcript = root / "Русский é 日本語 😀.jsonl"
    transcript.write_text(json.dumps({"type": "session_meta", "payload": {"id": SESSION}}) + "\n",
                          encoding="utf-8")
    env.update(CODEX_HOME=str(sandbox), TOKENECONOMIZER_HOME=str(state),
               TE_FOLD_SYNC="1", TE_REPOMAP="off", TE_HISTORY_IMPORT="off")
    # Check the preferred root and compatibility fallback in separate shell runs.
    root_key = "CLAUDE_PLUGIN_ROOT" if pipeline else "PLUGIN_ROOT"
    env[root_key] = str(plugin)
    for event in EVENTS:
        print(f"  {event}", end=" ", flush=True)
        started = time.monotonic()
        result = invoke(shell, commands[event], message(event, root, transcript), root, env,
                        pipeline, utf8_console)
        assert result.returncode == 0, (event, pipeline, result.stderr)
        assert isinstance(json.loads(result.stdout.decode("utf-8")), dict), (event, pipeline)
        print(f"{time.monotonic() - started:.2f}s", flush=True)
        if event == "SessionStart":
            records = list(state.rglob(f"sessions/{SESSION}.json"))
            assert len(records) == 1, (event, pipeline, records)
            assert json.loads(records[0].read_bytes())["transcript"] == str(transcript)

    start = commands["SessionStart"]
    payload = message("SessionStart", root, transcript)
    del env[root_key]
    missing = invoke(shell, start, payload, root, env, pipeline, utf8_console)
    assert missing.returncode != 0 and b"plugin root is missing" in missing.stderr
    failing = sandbox / "failing plugin"
    (failing / "scripts").mkdir(parents=True)
    # A missing script also exits with 2. Use a distinct status to prove Python
    # reached this specific script, even when PowerShell cannot load modules.
    (failing / "scripts" / "te_bootstrap.py").write_text("raise SystemExit(37)\n", encoding="utf-8")
    env[root_key] = str(failing)
    assert invoke(shell, start, payload, root, env, pipeline, utf8_console).returncode == 37
    if not pipeline and not utf8_console:
        standalone = "$PSModuleAutoLoadingPreference = 'None'\n" + start
        assert invoke(shell, standalone, payload, root, env, False, False).returncode == 37


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("marketplace", type=Path)
    parser.add_argument("--shell", default="pwsh.exe")
    parser.add_argument("--scratch", type=Path, help="directory for isolated temporary state")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("The Windows PowerShell smoke check requires Windows")
    shell = shutil.which(args.shell)
    if not shell:
        parser.error("PowerShell executable not found")
    shell = str(Path(shell).resolve(strict=True))
    marketplace = args.marketplace.resolve(strict=True)
    materializer = runpy.run_path(str(Path(__file__).with_name("materialize.py")))
    materializer["verify"](marketplace, materializer["python_binding"]())
    plugin = marketplace / "tokeneconomizer"
    hook_file = plugin / "hooks/codex-hooks.json"
    hooks = json.loads(hook_file.read_bytes())["hooks"]
    assert set(hooks) == set(EVENTS)
    commands = {event: hooks[event][0]["hooks"][0]["commandWindows"] for event in EVENTS}
    for utf8_console in (False, True):
        encoding = "CP65001" if utf8_console else "default console encoding"
        for pipeline in (False, True):
            transport = "one-line pipeline" if pipeline else "direct stdin"
            print(f"{Path(shell).name}, {transport} ({encoding})", flush=True)
            with tempfile.TemporaryDirectory(prefix="te-smoke-", dir=args.scratch) as temporary:
                exercise(shell, commands, Path(temporary).resolve(), plugin, pipeline, utf8_console)
            print(f"{transport} ({encoding}): four hooks, UTF-8 session path, missing root and exit status passed")


if __name__ == "__main__":
    main()

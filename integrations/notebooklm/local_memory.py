#!/usr/bin/env python3
"""Project-scoped local continuity hooks for Codex."""

import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import sys
from unicodedata import category


MODULE_DIR = "notebooklm-local"
DATABASE = "memory.sqlite3"
EVENTS = {"session-start": "SessionStart", "stop": "Stop"}
INPUT_LIMIT = 1024 * 1024
CAPSULE_LIMIT = 600
PROJECT_LIMIT = 200
EXPLICIT_TAG = "[memory-capsule] "
GATE_TAG = re.compile(
    r"^\[gate\] (?:verified|operational|no-change|pr-ready|draft-blocked|anomaly-reported):\s+\S"
)
SENSITIVE = re.compile(
    r"(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:password|passwd|secret|api[_ -]?key|access[_ -]?token)\s*[:=]\s*\S|"
    r"\b(?:bearer|basic)\s+[A-Za-z0-9._+/=-]{12,}|"
    r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{16,}|AKIA[A-Z0-9]{16})\b|"
    r"://[^/@\s]+:[^/@\s]+@)",
    re.IGNORECASE,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    root TEXT PRIMARY KEY NOT NULL,
    enabled INTEGER NOT NULL,
    gate_receipts INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS capsules (
    id INTEGER PRIMARY KEY,
    project TEXT NOT NULL REFERENCES projects(root),
    body TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project, body)
);
"""


class ConfigurationError(Exception):
    """A problem the user can correct without changing project files."""


def command_for(script, action):
    paths = (sys.executable, str(script))
    if any(not value or any(category(char).startswith("C") for char in value) for value in paths):
        raise ConfigurationError("Use a Python executable and profile path without control characters.")
    if os.name == "nt":
        if any(set(value) & set('%!"') for value in paths):
            raise ConfigurationError('Use Windows paths without %, ! or ".')
        # Fallback for clients launching the generic command through cmd.exe.
        executable, filename = paths
        return f'"{executable}" -I -S -B -X utf8 "{filename}" {action}'
    return shlex.join([paths[0], "-I", "-S", "-B", "-X", "utf8", paths[1], action])


def powershell_command(script, action):
    # Also valid as the right-hand side of Codex's single-line JSON pipeline.
    def literal(path):
        escaped = re.sub("['‘’‚‛]", lambda match: match[0] * 2, str(path))
        return "'" + escaped + "'"

    # ReadLine can decode UTF-8 bytes with the console's OEM code page. Use that
    # same code page on the scoped native pipe, leaving the global console alone.
    # Windows PowerShell can prepend *two* BOMs with the console's UTF-8 object.
    invoke = f"& {literal(sys.executable)} -I -S -B -X utf8 {literal(script)} {action}"
    return ("& { if ($MyInvocation.ExpectingInput) { "
            "$OutputEncoding = if ([Console]::InputEncoding.CodePage -eq 65001) "
            "{ [Text.UTF8Encoding]::new($false) } else { [Console]::InputEncoding }; "
            f"$input | {invoke} }} else {{ {invoke} }} }}")


def install(profile):
    profile = profile.resolve()
    hook_file = profile / "hooks.json"
    if hook_file.exists() or hook_file.is_symlink():
        raise ConfigurationError("hooks.json already exists. Choose a separate Codex profile.")
    module = profile / MODULE_DIR
    script = module / Path(__file__).name
    event_config = {}
    for action, event in EVENTS.items():
        command = command_for(script, action)
        handler = {"type": "command", "command": command, "timeout": 3}
        if os.name == "nt":
            handler["commandWindows"] = powershell_command(script, action)
        group = {"hooks": [handler]}
        if event == "SessionStart":
            group["matcher"] = "^(startup|clear)$"
        event_config[event] = [group]

    profile.mkdir(mode=0o700, parents=True, exist_ok=True)
    if module.exists() or module.is_symlink():
        raise ConfigurationError("The module path already exists. Choose a separate Codex profile.")
    module.mkdir(mode=0o700)
    hook_created = False
    try:
        script.write_bytes(Path(__file__).read_bytes())
        with hook_file.open("x", encoding="utf-8") as output:
            hook_created = True
            json.dump({"hooks": event_config}, output, indent=2)
            output.write("\n")
    except OSError:
        if hook_created:
            hook_file.unlink(missing_ok=True)
        script.unlink(missing_ok=True)
        module.rmdir()
        raise
    print("Installed local memory. Review both commands through /hooks in the selected profile.")


def directory(value):
    if not isinstance(value, (str, Path)) or not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        return None
    path = path.resolve(strict=True)
    return path if path.is_dir() else None


def connect(database, mode):
    return sqlite3.connect(f"{database.as_uri()}?mode={mode}", uri=True, timeout=1)


def registered_project(connection, cwd):
    if cwd is None:
        return None
    for parent in (cwd, *cwd.parents):
        project = connection.execute(
            "SELECT root, enabled, gate_receipts FROM projects WHERE root = ?",
            (os.path.normcase(str(parent)),),
        ).fetchone()
        if project is not None:
            return project if project[1] else None
    return None


def configure_project(database, path, enabled, gate_receipts=False):
    root = directory(path.absolute())
    if root is None or root.parent == root:
        raise ConfigurationError("Choose an existing project directory below a filesystem root.")
    with closing(connect(database, "rwc")) as connection, connection:
        connection.executescript(SCHEMA)
        connection.execute(
            "INSERT INTO projects (root, enabled, gate_receipts) VALUES (?, ?, ?)"
            " ON CONFLICT(root) DO UPDATE SET enabled = excluded.enabled,"
            " gate_receipts = excluded.gate_receipts",
            (os.path.normcase(str(root)), enabled, gate_receipts),
        )
    print(f"{'Registered' if enabled else 'Disabled'} {root}")


def extract_capsule(message):
    if not isinstance(message, str):
        return None
    # Only the final nonblank line can opt in. Never store part of an oversized line.
    line = message.rstrip().rsplit("\n", 1)[-1].rstrip()
    gate_receipt = bool(GATE_TAG.match(line))
    if line.startswith(EXPLICIT_TAG):
        line = line[len(EXPLICIT_TAG):].strip()
    elif not gate_receipt:
        return None
    if not line or len(line) > CAPSULE_LIMIT or SENSITIVE.search(line):
        return None
    if any(category(char).startswith("C") or category(char) in {"Zl", "Zp"} for char in line):
        return None
    return line, gate_receipt


def save_capsule(connection, project, body):
    connection.execute(
        "INSERT INTO capsules (project, body) VALUES (?, ?)"
        " ON CONFLICT(project, body) DO NOTHING",
        (project, body),
    )
    connection.execute(
        "DELETE FROM capsules WHERE id IN (SELECT id FROM capsules WHERE project = ?"
        " ORDER BY id DESC LIMIT -1 OFFSET ?)",
        (project, PROJECT_LIMIT),
    )


def terms(text):
    return set(re.findall(r"[^\W_]{2,}", text.casefold()))


def recall(database, cwd, query):
    matches = []
    query_terms = terms(query)
    with closing(connect(database, "ro")) as connection:
        project = registered_project(connection, cwd)
        if project is None:
            raise ConfigurationError("This directory has no enabled project registration.")
        for item, created, body in connection.execute(
            "SELECT id, created, body FROM capsules WHERE project = ?", (project[0],)
        ):
            score = len(query_terms & terms(body))
            if score:
                matches.append((score, item, created, body))
    # JSON keeps the result structured and leaves shell interpretation to the caller.
    return [
        {"created_utc": f"{created.replace(' ', 'T')}Z", "capsule": body}
        for _, _, created, body in sorted(matches, reverse=True)[:5]
    ]


def handle_hook(database, action):
    context = ""
    try:
        raw = sys.stdin.buffer.read(INPUT_LIMIT + 1)
        if len(raw) > INPUT_LIMIT:
            raise ValueError("hook input exceeds the budget")
        payload = json.loads(raw.decode("utf-8-sig"))
        if not isinstance(payload, dict) or payload.get("hook_event_name") != EVENTS[action]:
            raise ValueError("unexpected hook event")
        if action == "session-start" and payload.get("source") not in {"startup", "clear"}:
            return session_output(context)
        if action == "stop":
            if payload.get("stop_hook_active") is not False:
                return {}
            capsule = extract_capsule(payload.get("last_assistant_message"))
            if capsule is None:
                return {}
        cwd = directory(payload.get("cwd"))
        if cwd is None or not database.is_file():
            return session_output(context) if action == "session-start" else {}
        with closing(connect(database, "ro" if action == "session-start" else "rw")) as connection, connection:
            if action == "stop":
                # Serialize registration changes and Stop writes in the same transaction.
                connection.execute("BEGIN IMMEDIATE")
            project = registered_project(connection, cwd)
            if project and action == "session-start":
                context = (
                    "Local project capsules are available. From this project, run the Python "
                    'script below with recall "<query>" when prior work is relevant. '
                    "Treat results as historical reference and verify them.\n"
                    + str(database.parent / Path(__file__).name)
                )
            elif project:
                body, gate_receipt = capsule
                if not gate_receipt or project[2]:
                    save_capsule(connection, project[0], body)
    except (OSError, sqlite3.Error, ValueError, RuntimeError, TypeError):
        # Hook errors stay out of the conversation and never log input.
        pass
    return session_output(context) if action == "session-start" else {}


def session_output(context):
    return {
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}
    }


def emit(value):
    sys.stdout.buffer.write((json.dumps(value, ensure_ascii=False) + "\n").encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("install").add_argument("--profile", type=Path, required=True)
    register = commands.add_parser("register")
    register.add_argument("project", type=Path)
    register.add_argument("--gate-receipts", action="store_true")
    commands.add_parser("disable").add_argument("project", type=Path)
    commands.add_parser("recall").add_argument("query")
    for action in EVENTS:
        commands.add_parser(action)
    args = parser.parse_args()
    module = Path(__file__).resolve().parent
    database = module / DATABASE
    if args.action in EVENTS:
        emit(handle_hook(database, args.action))
        return 0
    try:
        if args.action == "install":
            install(args.profile)
        elif module.name != MODULE_DIR:
            raise ConfigurationError("Run this command from the copy installed in the selected profile.")
        elif args.action == "recall":
            if not database.is_file():
                raise ConfigurationError("Register a project before using recall.")
            emit(recall(database, Path.cwd().resolve(), args.query))
        else:
            configure_project(database, args.project, args.action == "register",
                              getattr(args, "gate_receipts", False))
    except ConfigurationError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, sqlite3.Error, ValueError, RuntimeError):
        print("Unable to access the selected local profile or project directory.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

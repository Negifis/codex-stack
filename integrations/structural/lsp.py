#!/usr/bin/env python3
"""Query the pinned TypeScript language server from a trusted checkout."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
EXTENSIONS = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
POSITION_TOOLS = ("goto_definition", "find_references", "prepare_rename")


def verified_file(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{path.name} does not match its pinned SHA-256")
    return data


def process_environment(node: Path, scratch: Path) -> dict[str, str]:
    windows_keys = {"SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT"}
    environment = {key: value for key, value in os.environ.items()
                   if key.upper() in windows_keys}
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "TMPDIR"):
        environment[key] = str(scratch)
    environment["PATH"] = str(node.parent)
    return environment


def call(workspace: Path, tool: str, arguments: dict) -> str:
    settings = json.loads((ROOT / "runtime.json").read_bytes())
    node = Path(settings["node"])
    bundle = ROOT / "lazycodex-lsp.mjs"
    verified_file(bundle, settings["lazycodex_sha256"])
    modules = ROOT / "node_modules"
    server = modules / "typescript-language-server/lib/cli.mjs"
    tsserver = modules / "typescript/lib/tsserver.js"
    if not node.is_absolute() or not all(path.is_file() for path in (node, server, tsserver)):
        raise ValueError("The configured Node.js or pinned language server is missing")

    with tempfile.TemporaryDirectory(prefix="codex-lsp-") as directory:
        scratch = Path(directory)
        config = scratch / "lsp-client.json"
        config.write_text(json.dumps({"lsp": {"typescript": {
            "command": [str(node), str(server), "--stdio"],
            "extensions": list(EXTENSIONS),
            "priority": 100,
            "initialization": {
                "disableAutomaticTypingAcquisition": True,
                "tsserver": {"path": str(tsserver), "useSyntaxServer": "never"},
            },
        }}}), encoding="utf-8")
        environment = process_environment(node, scratch)
        environment.update(
            LSP_TOOLS_MCP_CWD=str(workspace),
            # A nonempty path list with zero entries suppresses project configuration.
            LSP_TOOLS_MCP_PROJECT_CONFIG=os.pathsep,
            LSP_TOOLS_MCP_USER_CONFIG=str(config),
            LSP_TOOLS_MCP_INSTALL_DECISIONS=str(scratch / "install-decisions.json"),
        )
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": tool, "arguments": arguments}}
        result = subprocess.run([str(node), str(bundle), "mcp"], cwd=ROOT, env=environment,
                                input=json.dumps(request) + "\n", capture_output=True,
                                encoding="utf-8", timeout=95)
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"LazyCodex LSP exited with {result.returncode}")

    response = json.loads(result.stdout)
    if "error" in response:
        raise ValueError(response["error"]["message"])
    outcome = response["result"]
    output = "\n".join(part["text"] for part in outcome["content"] if part["type"] == "text")
    if outcome.get("isError") or (outcome.get("details") or {}).get("error"):
        raise ValueError(output)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="tool", required=True)
    commands.add_parser("status")
    for tool in ("symbols", "diagnostics", *POSITION_TOOLS):
        command = commands.add_parser(tool)
        command.add_argument("file", type=Path)
        if tool in POSITION_TOOLS:
            command.add_argument("line", type=int, help="one-based line")
            command.add_argument("column", type=int, help="zero-based UTF-16 column")
    args = parser.parse_args()
    try:
        workspace = Path.cwd().resolve()
        arguments = {}
        if args.tool != "status":
            file = args.file.resolve(strict=True)
            if not file.is_relative_to(workspace) or not file.is_file():
                raise ValueError("Select an existing file inside the current checkout")
            if file.suffix.lower() not in EXTENSIONS:
                raise ValueError("Select a TypeScript or JavaScript file")
            arguments["filePath"] = str(file)
        if args.tool in POSITION_TOOLS:
            if args.line < 1 or args.column < 0:
                raise ValueError("Use a one-based line and a nonnegative UTF-16 column")
            arguments.update(line=args.line, character=args.column)
        if args.tool == "symbols":
            arguments["scope"] = "document"
        if args.tool == "diagnostics":
            arguments["severity"] = "error"
        print(call(workspace, args.tool, arguments))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"LSP request failed: {error}\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())

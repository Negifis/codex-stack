#!/usr/bin/env python3
"""Install the pinned standalone LazyCodex LSP into a new profile/stack/lsp directory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import urllib.request


ROOT = Path(__file__).resolve().parent
REVISION = "700662cf396c513ee324c3e9df12b62a4c89413d"
SOURCE = f"https://raw.githubusercontent.com/code-yeongyu/lazycodex/{REVISION}"
BUNDLE = "plugins/omo/components/lsp-tools-mcp/dist/cli.js"
BUNDLE_SHA = "e8d00a7eec244d1ac68efa359812e955748c40f5f9896fecb7e8ea8168d5b8a5"
LICENSE_SHA = "b083425948376611de9b92b0aeb7377e604505756ea427e541a34d9b030d4dc1"
DOWNLOAD_LIMIT = 1024 * 1024
MINIMUM_NODE = (22, 22, 2)


def fetch(relative: str, expected: str) -> bytes:
    with urllib.request.urlopen(f"{SOURCE}/{relative}", timeout=30) as response:
        content = response.read(DOWNLOAD_LIMIT + 1)
    if len(content) > DOWNLOAD_LIMIT or hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"{relative} does not match the pinned upstream SHA-256")
    return content


def node_on_path() -> Path:
    name = "node.exe" if os.name == "nt" else "node"
    for entry in os.get_exec_path():
        path = Path(entry.strip('"'))
        if path.is_absolute() and (path / name).is_file():
            return path / name
    raise ValueError("Install Node.js or pass --node with the path to its executable")


def detect_npm(node: Path) -> Path:
    choices = (
        node.parent / "node_modules/npm/bin/npm-cli.js",
        node.parent.parent / "lib/node_modules/npm/bin/npm-cli.js",
    )
    for path in choices:
        if path.is_file():
            return path
    for entry in os.get_exec_path():
        path = Path(entry.strip('"'))
        launcher = path / "npm"
        if path.is_absolute() and launcher.is_symlink():
            target = launcher.resolve()
            if target.is_file() and target.name == "npm-cli.js":
                return target
    raise ValueError("Install the npm CLI or pass --npm-cli with the path to npm-cli.js")


def install(profile: Path, node: Path, npm: Path) -> Path:
    if not profile.is_dir():
        raise ValueError("Select an existing Codex profile directory")
    stack = profile / "stack"
    target = stack / "lsp"
    if stack.resolve() != stack or os.path.lexists(target):
        raise ValueError("The profile stack must be local and stack/lsp must be new")
    if not node.is_file() or not npm.is_file():
        raise ValueError("Select existing Node.js and npm CLI files")

    tools = runpy.run_path(str(ROOT / "lsp.py"))
    with tempfile.TemporaryDirectory(prefix=".codex-lsp-", dir=profile) as directory:
        stage = Path(directory)
        scratch = stage / "scratch"
        scratch.mkdir()
        env = tools["process_environment"](node, scratch)
        build = stage / "lsp"
        build.mkdir()
        version = subprocess.run([str(node), "--version"], env=env, cwd=scratch,
                                 capture_output=True, text=True, timeout=15, check=True).stdout.strip()
        match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version)
        if not match or tuple(map(int, match.groups())) < MINIMUM_NODE:
            raise ValueError(f"Node.js 22.22.2 or newer is required (found {version})")

        (build / "lazycodex-lsp.mjs").write_bytes(fetch(BUNDLE, BUNDLE_SHA))
        (build / "LAZYCODEX-LICENSE").write_bytes(fetch("LICENSE", LICENSE_SHA))
        for name in ("package.json", "package-lock.json", "lsp.py"):
            shutil.copyfile(ROOT / name, build / name)
        user_config = scratch / "user.npmrc"
        global_config = scratch / "global.npmrc"
        user_config.touch()
        global_config.touch()
        subprocess.run(
            [str(node), str(npm), "ci", "--ignore-scripts", "--omit=dev", "--no-audit",
             "--no-fund", "--no-bin-links", "--no-update-notifier", "--workspaces=false", "--engine-strict",
             "--registry=https://registry.npmjs.org/", "--userconfig", str(user_config),
             "--globalconfig", str(global_config), "--cache", str(scratch / "npm-cache")],
            env=env, cwd=build, timeout=180, check=True,
        )
        (build / "runtime.json").write_text(json.dumps({
            "node": str(node),
            "lazycodex_revision": REVISION,
            "lazycodex_sha256": BUNDLE_SHA,
        }, indent=2) + "\n", encoding="utf-8")
        subprocess.run([sys.executable, "-I", "-S", "-B", str(build / "lsp.py"), "status"],
                       env=env, cwd=scratch, timeout=110, check=True, stdout=subprocess.DEVNULL)
        stack.mkdir(exist_ok=True)
        if stack.resolve(strict=True) != stack or os.path.lexists(target):
            raise ValueError("The installation path changed during setup")
        build.rename(target)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, type=Path, help="existing Codex profile root")
    parser.add_argument("--node", type=Path, help="Node.js executable (defaults to PATH)")
    parser.add_argument("--npm-cli", type=Path, help="npm-cli.js (defaults to Node.js npm)")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("Python 3.11 or later is required")
    try:
        node = (args.node or node_on_path()).resolve(strict=True)
        npm = (args.npm_cli or detect_npm(node)).resolve(strict=True)
        print(install(args.profile.resolve(strict=True), node, npm))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"LSP installation failed: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

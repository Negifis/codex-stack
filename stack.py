#!/usr/bin/env python3
"""Build a separate Codex home. No authentication, service calls or inherited grants."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "catalog"
MODE = ROOT / "integrations" / "code-mode"
MARKER = Path("stack/catalog/skills.json")
OPTIONS = {"context7", "chrome-devtools", "gitlab", "jev-workflow", "code-mode"}


class Invalid(ValueError):
    """A message safe to display even when configuration includes private data."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def linked(path):
    if not os.path.lexists(path):
        return False
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def destination(value):
    path = Path(value).expanduser().absolute()
    require(not any(linked(p) for p in (path, *path.parents)), "home contains a link or junction")
    path = path.resolve()
    require(not path.is_relative_to(ROOT) and not ROOT.is_relative_to(path),
            "keep the profile outside the source checkout")
    require(not any(ord(ch) < 32 for ch in str(path)), "unsupported control character in profile path")
    return path


def local_file(value):
    require(isinstance(value, str) and Path(value).is_absolute(), "an absolute local file path is required")
    path = Path(value).resolve(strict=True)
    require(path.is_file() and not path.is_relative_to(ROOT), "keep local files outside this checkout")
    return path.as_posix()


def options(path):
    if path is None:
        return {}
    data = read(Path(local_file(str(Path(path).expanduser().resolve()))))
    require(isinstance(data, dict) and data.keys() <= OPTIONS, "unknown local option")
    return data


def fields(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(required) | set(optional),
            "wrong fields for a local integration")


def gitlab_url(value):
    require(isinstance(value, str) and re.fullmatch(r"https://[A-Za-z0-9.:-]+(?:/[\w.-]+)*/api/v4/mcp", value),
            "use an HTTPS GitLab MCP endpoint without query or credentials")
    parts = urlsplit(value)
    require(parts.hostname and parts.port != 0 and not parts.hostname.endswith(".invalid")
            and not {"..", "."}.intersection(parts.path.split("/")), "invalid GitLab MCP endpoint")
    return value


def services(home, settings):
    result = []
    python = Path(sys.executable).resolve().as_posix()
    if "context7" in settings:
        auth = settings["context7"]
        require(auth in ("public", "env"), "context7 needs public or env")
        result.extend(['[mcp_servers.context7]', 'url = "https://mcp.context7.com/mcp"'])
        if auth == "env":
            result.append('env_http_headers = { CONTEXT7_API_KEY = "CONTEXT7_API_KEY" }')
    if "chrome-devtools" in settings:
        item = settings["chrome-devtools"]
        fields(item, {"node", "entry"})
        node, entry = local_file(item["node"]), local_file(item["entry"])
        require(Path(node).name.lower() in ("node", "node.exe") and entry.endswith("/chrome-devtools-mcp.js"),
                "expected Node and the installed Chrome DevTools MCP entry")
        args = [entry, "--isolated", "--headless", "--no-usage-statistics", "--no-performance-crux"]
        result.extend(["[mcp_servers.chrome-devtools]", f"command = {quote(node)}", f"args = {quote(args)}",
                       "startup_timeout_sec = 20", "tool_timeout_sec = 60",
                       '[mcp_servers.chrome-devtools.env]', 'CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS = "1"'])
    if "jev-workflow" in settings:
        item = settings["jev-workflow"]
        fields(item, {"adapter"})
        adapter = local_file(item["adapter"])
        require(adapter.endswith(".py"), "expected a local Jev Python adapter")
        result.extend(["[mcp_servers.jev-workflow]", f"command = {quote(python)}",
                       f'args = [{quote(adapter)}, "--mcp"]'])
    if "code-mode" in settings:
        item = settings["code-mode"]
        fields(item, {"engine", "bindings"}, {"env_vars"})
        variables = item.get("env_vars", [])
        require(isinstance(variables, list) and all(isinstance(s, str) and
                re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", s) for s in variables),
                "env_vars must contain variable names only")
        args = ["--engine", local_file(item["engine"]), "--bindings", local_file(item["bindings"])]
        check = subprocess.run([python, "-I", "-S", "-B", str(MODE / "launch.py"), *args, "--check"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        require(check.returncode == 0, "code-mode descriptors rejected, run launch.py --check")
        command = ["-I", "-S", "-B", (home / "stack/code-mode/launch.py").as_posix(), *args]
        result.extend(["[mcp_servers.code-mode]", f"command = {quote(python)}", f"args = {quote(command)}",
                       f"env_vars = {quote(variables)}", "startup_timeout_sec = 20", "tool_timeout_sec = 90",
                       "[mcp_servers.code-mode.tools.execute_code]", 'approval_mode = "prompt"'])
    return result


def disabled_paths(home, shared):
    """Keep local overrides scoped to this home, including resolved junction targets."""
    for name, meta in read(CATALOG / "skills.json").items():
        if meta["mode"] == "disabled":
            yield home / "skills" / name / "SKILL.md"
        other = shared / name / "SKILL.md"
        if other.is_file():
            resolved = other.resolve(strict=True)
            if not resolved.is_relative_to(home):
                yield resolved


def render(home, settings, network=False, inherit_all=False, shared=None):
    files = {}
    src = ROOT / "profile"
    for path in sorted(src.rglob("*")):
        require(not linked(path), "link in profile source")
        if not path.is_file():
            continue
        key = path.relative_to(src)
        require(re.fullmatch(r"(?:[a-z0-9-]+\.)?config\.toml|AGENTS\.override\.md|agents/[\w-]+\.toml|"
                             r"skills/[\w-]+/(?:SKILL\.md|agents/openai\.yaml|references/local-policy\.md)|"
                             r"stack/workflows/[\w-]+\.md", key.as_posix()), "unexpected file in profile source")
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".toml":
            text = text.replace("{{CODEX_HOME}}", quote(home.as_posix())[1:-1])
        if key.name == "config.toml":
            if network:
                text = text.replace("network_access = false", "network_access = true")
            if inherit_all:
                text = text.replace('inherit = "core"', 'inherit = "all"')
            extra = services(home, settings)
            shared = shared if shared is not None else Path.home() / ".agents/skills"
            for skill in dict.fromkeys(disabled_paths(home, shared)):
                extra.extend(["[[skills.config]]", f"path = {quote(skill.as_posix())}", "enabled = false"])
            text += "\n" + "\n".join(extra) + "\n"
        if key.name == "gitlab.config.toml" and "gitlab" in settings:
            text = text.replace("https://gitlab.example.invalid/api/v4/mcp", gitlab_url(settings["gitlab"]))
            text = text.replace("enabled = false", "enabled = true")
        if path.suffix == ".toml":
            tomllib.loads(text)
        files[key] = text.encode("utf-8")
    for name in ("skills", "references", "github", "plugins", "marketplaces", "mcp", "packages", "managed-skills"):
        path = CATALOG / (name + ".json")
        files[Path("stack/catalog") / path.name] = path.read_bytes()
    for name in ("launch.py", "catalog.json"):
        files[Path("stack/code-mode") / name] = (MODE / name).read_bytes()
    files[Path("stack/SOURCES.md")] = (ROOT / "docs/SOURCES.md").read_bytes()
    return files


def differences(root, files):
    for relative, expected in files.items():
        path = root / relative
        if any(linked(root / p) for p in (relative, *relative.parents)):
            yield relative
        elif not path.is_file() or path.read_bytes() != expected:
            yield relative


def profile(args):
    home = destination(args.home)
    settings = options(args.local)
    files = render(home, settings, args.network, args.inherit_all, args.shared_skills)
    if args.action == "check":
        require(home.is_dir(), "profile directory missing")
        changed = list(differences(home, files))
        for key in changed:
            print("missing or changed:", key.as_posix())
        require(not changed, "profile differs, nothing was written")
        print(f"OK: {len(files)} managed files match")
        return
    require(not os.path.lexists(home), "choose a new home, or use check for an existing profile")
    require(home.parent.is_dir(), "create the parent directory first")
    if args.dry_run:
        print(f"Plan: {len(files)} files in a new home, {len(settings)} local options")
        return
    with tempfile.TemporaryDirectory(prefix=".codex-stack-", dir=home.parent) as temp:
        stage = Path(temp) / "profile"
        stage.mkdir(mode=0o700)
        for key, data in files.items():
            path = stage / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (stage / "notebook-inbox").mkdir()
        (stage / "stack/references").mkdir()
        require(not list(differences(stage, files)), "could not verify staged files")
        require(not os.path.lexists(home), "home appeared during installation")
        stage.rename(home)
    print(f"Installed {len(files)} files in a new home. No plugin installs or grants.")


def ref_plan(name, ref, sources):
    require(re.fullmatch(r"[a-z0-9-]+", name), "invalid reference name")
    source = sources[ref["source"]]
    slug = source["url"].removeprefix("https://github.com/")
    require(re.fullmatch(r"[\w.-]+/[\w.-]+", slug) and ".." not in slug, "invalid reference source")
    revision = source["observedHead"]
    require(re.fullmatch("[0-9a-f]{40}", revision), "invalid reference revision")
    require(ref["entry"] in ref["docs"], "missing reference entry")
    base = PurePosixPath(ref["entry"]).parent
    for key, digest in ref["docs"].items():
        path = PurePosixPath(key)
        require(re.fullmatch(r"[a-zA-Z0-9._/-]+\.md", key) and ".." not in path.parts
                and not path.is_absolute() and path.is_relative_to(base)
                and re.fullmatch("[0-9a-f]{64}", digest), "invalid reference path or checksum")
        url = f"https://raw.githubusercontent.com/{slug}/{revision}/{key}"
        yield Path(name) / path.relative_to(base), url, digest


def fetch(item):
    key, url, expected = item
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as reply:
                data = reply.read(1_000_001)
            break
        except OSError:
            if attempt == 2:
                raise Invalid(f"download failed for {key.as_posix()}") from None
    require(len(data) <= 1_000_000 and sha256(data).hexdigest() == expected,
            f"checksum mismatch for {key.as_posix()}")
    return key, data


def references(args):
    home = destination(args.home)
    catalog = read(CATALOG / "references.json")
    sources = read(CATALOG / "github.json")["sources"]
    names = sorted(catalog) if args.all else sorted(set(args.name))
    require(set(names) <= catalog.keys(), "unknown reference, see docs/SOURCES.md")
    root = home / "stack/references"
    require((home / MARKER).is_file() and root.is_dir() and not linked(home / "stack")
            and not linked(root), "use a profile created by this installer")
    plan = [step for key in names for step in ref_plan(key, catalog[key], sources)]
    require(len(set(path.as_posix().casefold() for path, _, _ in plan)) == len(plan),
            "reference paths collide")
    missing = []
    for path, url, digest in plan:
        target = root / path
        require(not any(linked(root / p) for p in (path, *path.parents)), "link in reference directory")
        if (root / path.parts[0]).exists():
            require(target.is_file() and sha256(target.read_bytes()).hexdigest() == digest,
                    f"local reference differs at {path.as_posix()}, keep it separate")
        else:
            missing.append((path, url, digest))
    if args.verify:
        require(not missing, f"{len(missing)} reference documents missing")
    elif missing:
        with tempfile.TemporaryDirectory(prefix=".download-", dir=root) as temp:
            with ThreadPoolExecutor(max_workers=5) as pool:
                for key, data in pool.map(fetch, missing):
                    path = Path(temp) / key
                    path.parent.mkdir(exist_ok=True, parents=True)
                    path.write_bytes(data)
            for path in Path(temp).iterdir():
                require(not os.path.lexists(root / path.name), "reference directory now exists")
                path.rename(root / path.name)
    print(f"OK: {len(names)} reference groups, {len(plan)} Markdown files, {len(missing)} fetched")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for name in ("install", "check"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--home", required=True, type=Path)
        cmd.add_argument("--local", type=Path, help="private options JSON outside this checkout")
        cmd.add_argument("--shared-skills", type=Path, help="shared skill root for this user, default ~/.agents/skills")
        cmd.add_argument("--network", action="store_true", help="allow sandbox network access")
        cmd.add_argument("--inherit-all", action="store_true", help="request full environment inheritance")
        if name == "install":
            cmd.add_argument("--dry-run", action="store_true")
        cmd.set_defaults(run=profile)
    refs = commands.add_parser("refs", help="fetch pinned upstream Markdown or verify it offline")
    refs.add_argument("--home", required=True, type=Path)
    selector = refs.add_mutually_exclusive_group(required=True)
    selector.add_argument("--name", action="append", help="repeat to select multiple references")
    selector.add_argument("--all", action="store_true")
    refs.add_argument("--verify", action="store_true")
    refs.set_defaults(run=references)
    args = cli.parse_args(argv)
    try:
        args.run(args)
    except Invalid as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    except (OSError, KeyError, ValueError, subprocess.SubprocessError) as error:
        print(f"Error: {type(error).__name__}. Check paths, formats and permissions.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

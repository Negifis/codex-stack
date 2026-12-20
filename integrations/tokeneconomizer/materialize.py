#!/usr/bin/env python3
"""Build, verify or review the pinned TokenEconomizer marketplace for Windows Codex."""

import argparse
from difflib import diff_bytes, unified_diff
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile
import urllib.request
import zipfile


HERE = Path(__file__).resolve().parent
REVISION = "7cdeb264383e9600445b1d86a6d5a4304a540ead"
ARCHIVE_URL = f"https://codeload.github.com/microsoft/TokenEconomizer/zip/{REVISION}"
ARCHIVE_SHA256 = "98e8181e9a16889cec1c5d24564b874af5dea18322a224f8e3a5fe8401cf09aa"
SOURCE_SHA256 = "fbc3746fc4875dcff28f40576fb846c33e07b0c385f397a894e6e4bc5d54be80"
CHANGES_SHA256 = "7eba378d4e4482dc67136d77b6d910d2a264173c1fe3627b9b1a969f9f693619"
TEMPLATE_SHA256 = "fc6cdae01bc680c3a06f2c06ab433ca2f1a0aa97b0d9a2eef0589b779efe27b7"
DOWNLOAD_LIMIT = 8 * 1024 * 1024
HOOKS = "tokeneconomizer/hooks/codex-hooks.json"
PYTHON_MARKER = b"__TOKENECONOMIZER_PYTHON__"
HOOK_COUNT = 4
SKILLS = ("config", "microskills", "repos", "status", "toolprune")
PLUGIN_INPUTS = {
    ".codex-plugin/plugin.json",
    "hooks/codex-hooks.json",
    "scripts/te",
    "scripts/te_bootstrap.py",
    *(f"codex-skills/{name}/SKILL.md" for name in SKILLS),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tree_digest(files: dict[str, bytes]) -> str:
    manifest = "".join(f"{sha256(files[name])}  {name}\n" for name in sorted(files))
    return sha256(manifest.encode("utf-8"))


def require_digest(name: str, expected: str, actual: str) -> None:
    if expected != actual:
        raise ValueError(f"{name} SHA-256 mismatch (got {actual}, expected {expected})")


def download_archive(archive: Path | None) -> bytes:
    if archive is None:
        with urllib.request.urlopen(ARCHIVE_URL, timeout=30) as response:
            data = response.read(DOWNLOAD_LIMIT + 1)
    else:
        with archive.open("rb") as source:
            data = source.read(DOWNLOAD_LIMIT + 1)
    if len(data) > DOWNLOAD_LIMIT:
        raise ValueError("Upstream archive exceeds the download limit")
    require_digest("Upstream archive", ARCHIVE_SHA256, sha256(data))
    return data


def package_path(path: str) -> str | None:
    if path == "LICENSE":
        return "tokeneconomizer/LICENSE"
    if path == ".claude-plugin/marketplace.json":
        return path
    if path.startswith("plugin/") and path.removeprefix("plugin/") in PLUGIN_INPUTS:
        return "tokeneconomizer/" + path.removeprefix("plugin/")
    if path == "tokeneconomizer/plugin/feedback.py":
        return None
    if path.startswith("tokeneconomizer/") and path.endswith((".py", ".md", ".json")):
        return "tokeneconomizer/lib/" + path
    return None


def upstream_files(data: bytes) -> dict[str, bytes]:
    root = f"TokenEconomizer-{REVISION}/"
    files = {}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.comment != REVISION.encode("ascii"):
            raise ValueError("Upstream archive revision does not match the pin")
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            if not entry.filename.startswith(root):
                raise ValueError("Unexpected entry outside the upstream archive root")
            source = entry.filename.removeprefix(root)
            target = package_path(source)
            if target is None:
                continue
            parts = PurePosixPath(target).parts
            if (".." in parts or "\\" in target or ":" in target
                    or stat.S_ISLNK(entry.external_attr >> 16) or target in files):
                raise ValueError("Unexpected path or duplicate in upstream archive")
            files[target] = archive.read(entry)
    return files


def staged_files(root: Path) -> dict[str, bytes]:
    files = {}
    for path in root.rglob("*"):
        if path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Unexpected link inside marketplace: {path.name}")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


def adapted_line(original: list[bytes], item: str | int | list) -> bytes:
    if type(item) is int and 1 <= item <= len(original):
        return original[item - 1]
    if isinstance(item, str) and "\n" not in item and "\r" not in item:
        return item.encode("utf-8") + b"\n"
    if isinstance(item, list) and len(item) == 4:
        number, column, count, text = item
        if (all(type(value) is int for value in (number, column, count))
                and 1 <= number <= len(original) and column >= 0 and count >= 0
                and isinstance(text, str) and "\n" not in text and "\r" not in text):
            line = original[number - 1].decode("utf-8").removesuffix("\n")
            if column + count <= len(line):
                return (line[:column] + text + line[column + count:] + "\n").encode("utf-8")
    raise ValueError("Invalid replacement line")


def apply_edits(content: bytes, edits: list) -> bytes:
    original = content.splitlines(keepends=True)
    result = []
    cursor = 0
    for edit in edits:
        if not isinstance(edit, list) or len(edit) != 3:
            raise ValueError("Invalid line range")
        start, count, replacement = edit
        if (type(start) is not int or type(count) is not int or count < 0
                or not cursor + 1 <= start <= len(original) + 1 - count
                or not isinstance(replacement, list)):
            raise ValueError("Invalid or overlapping line range")
        result.extend(original[cursor:start - 1])
        result.extend(adapted_line(original, item) for item in replacement)
        cursor = start - 1 + count
    result.extend(original[cursor:])
    return b"".join(result)


def build_template(archive: Path | None) -> tuple[dict[str, bytes], dict[str, bytes]]:
    source = upstream_files(download_archive(archive))
    require_digest("Selected upstream files", SOURCE_SHA256, tree_digest(source))
    changes = (HERE / "windows-codex-changes.json").read_bytes().replace(b"\r\n", b"\n")
    require_digest("Windows adaptation", CHANGES_SHA256, sha256(changes))
    manifest = json.loads(changes)
    if not isinstance(manifest, dict) or manifest.get("format") != 1:
        raise ValueError("Unexpected Windows adaptation format")
    edits_by_file = manifest.get("files")
    if not isinstance(edits_by_file, dict) or not edits_by_file.keys() <= source.keys():
        raise ValueError("Unexpected Windows adaptation format or path")
    template = dict(source)
    for filename, edits in edits_by_file.items():
        if not isinstance(edits, list):
            raise ValueError(f"Invalid edit list for {filename}")
        template[filename] = apply_edits(source[filename], edits)
    require_digest("Marketplace template", TEMPLATE_SHA256, tree_digest(template))
    return source, template


def review_diff(archive: Path | None) -> None:
    source, template = build_template(archive)
    for path in sorted(source):
        if source[path] == template[path]:
            continue
        lines = diff_bytes(unified_diff, source[path].splitlines(keepends=True),
                           template[path].splitlines(keepends=True),
                           f"a/{path}".encode("utf-8"), f"b/{path}".encode("utf-8"))
        sys.stdout.buffer.writelines(lines)


def python_binding() -> bytes:
    executable = Path(sys.executable).resolve(strict=True)
    if executable.suffix.lower() != ".exe" or not executable.is_file():
        raise ValueError("Use an installed Windows Python interpreter")
    # Escape string delimiters in PowerShell, then escape the literal for JSON.
    literal = "'" + str(executable).replace("'", "''").replace("‘", "‘‘").replace("’", "’’") + "'"
    return json.dumps(literal, ensure_ascii=True)[1:-1].encode("ascii")


def verify(root: Path, binding: bytes) -> str:
    files = staged_files(root)
    hooks = files.get(HOOKS, b"")
    if hooks.count(binding) != HOOK_COUNT:
        raise ValueError("Windows hooks do not use this Python interpreter")
    actual = tree_digest(files)
    files[HOOKS] = hooks.replace(binding, PYTHON_MARKER)
    require_digest("Marketplace template", TEMPLATE_SHA256, tree_digest(files))
    return actual


def materialize(output: Path, archive: Path | None, binding: bytes) -> str:
    if os.path.lexists(output):
        raise ValueError("Output must be a new directory")
    parent = output.parent.resolve(strict=True)
    output = parent / output.name
    _, files = build_template(archive)
    files[HOOKS] = files[HOOKS].replace(PYTHON_MARKER, binding)
    with tempfile.TemporaryDirectory(prefix=".te-build-", dir=parent) as temporary:
        root = Path(temporary) / "marketplace"
        root.mkdir()
        for relative, content in files.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        digest = verify(root, binding)
        # Windows rename fails if the destination appeared after the initial check.
        root.rename(output)
    return digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--out", type=Path, help="create a marketplace in a new directory")
    operation.add_argument("--verify", type=Path, help="verify a marketplace built with this Python")
    operation.add_argument("--diff", action="store_true", help="print a review diff against upstream")
    parser.add_argument("--archive", type=Path, help="use an existing copy of the exact upstream ZIP")
    args = parser.parse_args()
    if args.archive and args.verify:
        parser.error("--archive is available with --out or --diff")
    if sys.version_info < (3, 11):
        parser.error("Python 3.11 or later is required")
    if not args.diff and os.name != "nt":
        parser.error("Building and verifying the marketplace requires Windows")
    try:
        if args.diff:
            review_diff(args.archive)
            return 0
        binding = python_binding()
        digest = (materialize(args.out, args.archive, binding)
                  if args.out else verify(args.verify, binding))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"TokenEconomizer: {exc}\n")
    print(f"Marketplace SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

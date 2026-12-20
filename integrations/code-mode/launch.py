#!/usr/bin/env python3
"""Launch a user-supplied code-mode engine with an isolated upstream catalog."""

import argparse
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit


CATALOG = Path(__file__).with_name("catalog.json")
SYSTEM_ENV = {
    "APPDATA", "HOME", "LANG", "LOCALAPPDATA", "LOGNAME", "PATH", "PATHEXT",
    "SYSTEMROOT", "TEMP", "TMP", "TMPDIR", "USER", "USERNAME", "USERPROFILE",
    "WINDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
}
ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
HEADER_NAME = re.compile(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+")


class ConfigurationError(ValueError):
    pass


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigurationError("JSON object has duplicate keys")
        result[key] = value
    return result


def read_json(path, label):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise ConfigurationError(f"cannot read {label} as UTF-8 JSON") from None


def check_keys(value, keys, label):
    if not isinstance(value, dict) or set(value) - keys:
        raise ConfigurationError(f"{label} must be an object with supported fields")


def string_list(value, label, *, allow_empty_strings=False):
    if not isinstance(value, list) or any(
        not isinstance(item, str) or "\0" in item or (not allow_empty_strings and not item.strip())
        for item in value
    ):
        raise ConfigurationError(f"{label} must be an array of strings")
    return value


def existing_path(value, label, *, directory=False):
    if not isinstance(value, str) or "\0" in value:
        raise ConfigurationError(f"{label} must be an existing absolute path")
    path = Path(value)
    if not path.is_absolute() or not (path.is_dir() if directory else path.is_file()):
        raise ConfigurationError(f"{label} must be an existing absolute path")
    if not directory:
        executable = path.suffix.casefold() == ".exe" if os.name == "nt" else os.access(path, os.X_OK)
        if not executable:
            raise ConfigurationError(f"{label} must point to a native executable")
    return str(path)


def read_env(mapping, label, *, headers=False):
    if not isinstance(mapping, dict):
        raise ConfigurationError(f"{label} must map names to environment variable names")
    result = {}
    target_pattern = HEADER_NAME if headers else ENV_NAME
    for target, source in mapping.items():
        if not target_pattern.fullmatch(target) or not isinstance(source, str) or not ENV_NAME.fullmatch(source):
            raise ConfigurationError(f"{label} contains an invalid name")
        if not headers and target.upper().startswith("MCP_CODE_MODE_"):
            raise ConfigurationError(f"{label} contains a reserved name")
        value = os.environ.get(source)
        if value is None or value == "":
            raise ConfigurationError(f"{label} refers to an unset or empty environment variable")
        if headers and ("\r" in value or "\n" in value):
            raise ConfigurationError(f"{label} contains a multiline header value")
        result[target] = value
    return result


def remote_url(value, label):
    if isinstance(value, str) and not re.search(r"[\s\x00-\x1f\\]", value):
        try:
            parts = urlsplit(value)
            host = parts.hostname
            port_valid = parts.port != 0
        except ValueError:
            host = None
        if host and port_valid and parts.username is None and parts.password is None and "?" not in value and "#" not in value:
            if parts.scheme == "https" or (parts.scheme == "http" and host in {"127.0.0.1", "::1", "localhost"}):
                return value
    raise ConfigurationError(f"{label} must be an HTTPS or loopback HTTP URL without credentials, query, or fragment")


def build_upstreams(catalog, bindings):
    check_keys(bindings, {"mcpServers"}, "bindings")
    configured = bindings.get("mcpServers")
    if not isinstance(configured, dict) or set(configured) - catalog.keys():
        raise ConfigurationError("bindings.mcpServers must contain only known catalog IDs")

    upstreams = {}
    for name, binding in configured.items():
        profile = catalog[name]
        transport = profile["transport"]
        label = f"binding {name}"
        server = {"description": profile["label"], "eager": False}
        if transport == "stdio":
            check_keys(binding, {"command", "args", "envFrom", "enabledTools", "disabledTools"}, label)
            server["command"] = existing_path(binding.get("command"), f"{label} command")
            server["args"] = string_list(binding.get("args", []), f"{label} args", allow_empty_strings=True)
            if environment := read_env(binding.get("envFrom", {}), f"{label} envFrom"):
                server["env"] = environment
        else:
            check_keys(binding, {"url", "headersFromEnv", "enabledTools", "disabledTools"}, label)
            server["serverUrl"] = remote_url(binding.get("url"), f"{label} URL")
            if headers := read_env(binding.get("headersFromEnv", {}), f"{label} headersFromEnv", headers=True):
                server["headers"] = headers

        catalog_allow = profile.get("enabledTools", [])
        local_allow = string_list(binding.get("enabledTools", catalog_allow), f"{label} enabledTools")
        local_deny = string_list(binding.get("disabledTools", []), f"{label} disabledTools")
        denied = list(dict.fromkeys([*profile.get("disabledTools", []), *local_deny]))
        if "enabledTools" in binding and not local_allow:
            raise ConfigurationError(f"{label} enabledTools must contain at least one tool")
        if catalog_allow and not set(local_allow) <= set(catalog_allow):
            raise ConfigurationError(f"{label} enabledTools cannot broaden the catalog allowlist")
        allowed = [tool for tool in dict.fromkeys(local_allow) if tool not in denied]
        if local_allow and not allowed:
            raise ConfigurationError(f"{label} has no tools left after applying its denylist")
        if allowed:
            server["enabledTools"] = allowed
        if denied:
            server["disabledTools"] = denied
        upstreams[name] = server
    return {"mcpServers": upstreams}


def run_engine(command, cwd, environment, upstreams):
    with tempfile.TemporaryDirectory(prefix="code-mode-") as directory:
        state = Path(directory)
        config = state / "upstream_mcp.json"
        rule = state / "rules.md"
        config.write_text(json.dumps(upstreams, ensure_ascii=False) + "\n", encoding="utf-8")
        rule.write_text("# Code mode\n", encoding="utf-8")
        environment.update({
            "MCP_CODE_MODE_CONFIG": str(config),
            "MCP_CODE_MODE_CACHE": str(state / "catalog-cache.json"),
            "MCP_CODE_MODE_RULE_PATH": str(rule),
        })
        with subprocess.Popen(command, cwd=cwd, env=environment) as child:
            def forward(signum, _frame):
                if child.poll() is None:
                    child.send_signal(signum if os.name != "nt" else signal.SIGTERM)

            old_handler = signal.signal(signal.SIGTERM, forward)
            try:
                status = child.wait()
                return status if status >= 0 else 128 - status
            finally:
                signal.signal(signal.SIGTERM, old_handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True, help="local engine descriptor")
    parser.add_argument("--bindings", type=Path, required=True, help="local opt-in bindings")
    parser.add_argument("--check", action="store_true", help="validate without launching a process or contacting upstreams")
    args = parser.parse_args()
    try:
        catalog = read_json(CATALOG, "catalog")["upstreams"]
        upstreams = build_upstreams(catalog, read_json(args.bindings, "bindings"))
        descriptor = read_json(args.engine, "engine descriptor")
        check_keys(descriptor, {"command", "args", "cwd", "envFrom"}, "engine descriptor")
        command = [existing_path(descriptor.get("command"), "engine command")]
        command.extend(string_list(descriptor.get("args", []), "engine args", allow_empty_strings=True))
        cwd = existing_path(descriptor["cwd"], "engine cwd", directory=True) if "cwd" in descriptor else None
        environment = {key: value for key, value in os.environ.items() if key.upper() in SYSTEM_ENV}
        environment.update(read_env(descriptor.get("envFrom", {}), "engine envFrom"))
        if args.check:
            print(f"code-mode: {len(upstreams['mcpServers'])} enabled of {len(catalog)} catalog entries", file=sys.stderr)
            return 0
        return run_engine(command, cwd, environment, upstreams)
    except ConfigurationError as error:
        print(f"code-mode: {error}", file=sys.stderr)
    except OSError:
        print("code-mode: could not create isolated state or start the engine", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

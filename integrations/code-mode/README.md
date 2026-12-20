# Code mode

Code mode groups MCP tools behind a stdio server with `search_tools` and `execute_code`. This integration provides a launcher, a catalog of 21 upstream profiles, and local configuration templates. The launcher requires Python 3.11+ and a separately installed compatible engine supplied by the user. The engine is a private dependency without a verified public redistribution license.

[catalog.json](catalog.json) records each upstream's transport, lazy startup, tool filters, and public references. A source marked `adapter` identifies the public MCP server or its documentation. A `service` link describes the product or API. A `dependency` link identifies a package used by a separate local adapter. The DuckDB route needs a user-supplied SELECT-only adapter. Installing the MotherDuck package alone does not enforce that policy.

Versions describe the observed setup. A `localVariation` marker records a modified build or checkout, so the public revision alone cannot establish equivalence. The launcher's filters do not reproduce the originating machine's separate environment wrappers, service ACLs or read-only policies. Use narrowly scoped credentials and validate read-only behavior directly, especially for infrastructure, SSH, CRM and database servers. Keep bindings empty until these controls are in place.

## Set up a local instance

1. Copy [engine.example.json](engine.example.json) and [bindings.example.json](bindings.example.json) to a directory outside the checkout. Use files named `engine.json` and `bindings.json`, with access limited to your local account.
2. Set `engine.json`'s `command` to an absolute path to the engine's executable or runtime and place its entrypoint and other arguments in `args`. On Windows use a native `.exe`, such as the installed Node runtime with the engine's compiled entrypoint as its first argument. An optional absolute `cwd` sets the working directory for the engine and its child processes. If it is omitted, the current directory is inherited.
3. Keep `bindings.json` empty to start the engine alone. To enable an upstream, add just that profile's catalog ID to the `mcpServers` object and provide its transport settings. Review the adapter and the access it will receive before enabling it.
4. Validate the descriptors from the checkout root. Replace the illustrative paths with local paths on your machine.

```powershell
python -I -S -B integrations/code-mode/launch.py --engine path/to/local/engine.json --bindings path/to/local/bindings.json --check
```

5. Use [the local settings example](../../docs/CONNECT.md#настройка-mcp) with `stack.py install --home NEW_DIRECTORY --local SETTINGS_FILE`. In `code-mode`, set `engine`, `bindings` and only the required environment variable names in `env_vars`. The installer generates the MCP entry with isolated Python flags and `approval_mode = "prompt"` for `execute_code`.

Start Codex with the new `CODEX_HOME` and check `/mcp`. Search with the catalog ID in the `server` field, for example `{"server":"deepwiki"}`. Use the reported tool schema to prepare a call. Remove the MCP entry or set `enabled = false` to detach the integration. [Codex MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

## Bindings and access

The following illustrates both transports using placeholder paths, environment variable names, and a reserved example domain.

```json
{
  "mcpServers": {
    "gitlab": {
      "command": "/absolute/path/to/runtime",
      "args": ["/absolute/path/to/adapter"],
      "envFrom": {"ADAPTER_TOKEN": "LOCAL_ADAPTER_TOKEN"},
      "enabledTools": ["example_read_tool"]
    },
    "deepwiki": {
      "url": "https://example.invalid/mcp",
      "headersFromEnv": {"Authorization": "LOCAL_MCP_AUTH_HEADER"}
    }
  }
}
```

- A stdio binding accepts an absolute executable `command`, optional argument array `args`, and optional `envFrom` mapping from names expected by the adapter to variables available to the launcher. Windows commands use native executables. Use the actual tool IDs exposed by the selected adapter.
- A Streamable HTTP binding accepts an HTTPS URL or an HTTP URL on loopback. URLs accept a path and exclude credentials, query strings, and fragments. The optional `headersFromEnv` maps header names to variables available to the launcher. A variable mapped to `Authorization` supplies the complete header value.
- A binding may narrow `enabledTools` and add `disabledTools`. The catalog's allowlist sets the maximum scope when present. The combined denylist takes precedence. Remove the binding to disable the upstream. Every enabled profile remains lazy.
- The engine receives a limited set of OS environment variables. An optional `envFrom` in the engine descriptor adds variables needed by the engine itself. Use Codex `env_vars` if its host requires explicit forwarding from the launching session. Keep authentication values in environment variables rather than arguments or URLs. A trusted engine can read the credentials needed for active bindings, and stdio children may inherit engine-level variables.
- Tool filters restrict MCP tool names. Configure the service account, data source, and adapter with the intended permissions, including read-only service roles where appropriate.

## Engine contract

The engine serves MCP over stdio. It loads a JSON object with a `mcpServers` map from `MCP_CODE_MODE_CONFIG`. It must enforce `enabledTools`, `disabledTools`, and `eager: false` during discovery and execution. For stdio it receives `command`, `args`, and optional `env`. For Streamable HTTP it receives `serverUrl` and optional `headers`.

The launcher creates fresh temporary paths for `MCP_CODE_MODE_CONFIG`, `MCP_CODE_MODE_CACHE`, and `MCP_CODE_MODE_RULE_PATH` on each launch. These take precedence over ambient settings in the engine process. The config may contain credentials resolved from the environment, so the temporary directory must be under a location with user-private permissions. The launcher cleans it when the engine exits normally. An abrupt process kill can leave it on disk.

## Verification

```text
python -B integrations/code-mode/test_launch.py -v
```

The tests use a local stand-in to check stdio, empty defaults, temporary state, both binding shapes, and enforcement of policy constraints in the generated config. They run without network access. `launch.py --check` validates real local descriptors without starting the engine or connecting to any upstream.

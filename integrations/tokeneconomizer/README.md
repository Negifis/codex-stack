# TokenEconomizer for Windows Codex

This optional integration builds a local marketplace from
[Microsoft TokenEconomizer](https://github.com/microsoft/TokenEconomizer) at
[commit `7cdeb264383e9600445b1d86a6d5a4304a540ead`](https://github.com/microsoft/TokenEconomizer/commit/7cdeb264383e9600445b1d86a6d5a4304a540ead).
The [adaptation manifest](windows-codex-changes.json) stores line ranges and
replacement fragments. The build downloads the pinned upstream ZIP and includes
Microsoft's [MIT license](LICENSE-Microsoft.txt) inside the generated plugin.

## Build and verify

Install Python 3.11 or later and PowerShell 7 on Windows. Run the following from the
root of this checkout. Use the same Python installation for both commands.

```powershell
$marketplaces = Join-Path $env:LOCALAPPDATA 'CodexMarketplaces'
New-Item -ItemType Directory -Force $marketplaces | Out-Null
$marketplace = Join-Path $marketplaces 'tokeneconomizer-codex-windows'
python -I -S -B integrations/tokeneconomizer/materialize.py --out $marketplace
python -I -S -B integrations/tokeneconomizer/materialize.py --verify $marketplace
```

Choose a new destination. The builder checks the upstream ZIP, selected source
files, normalized adaptation manifest and resulting template by SHA-256. It verifies the
generated hook commands after binding them to the local Python executable and
prints the marketplace file digest. The digest includes the Python binding and
can differ across machines. To build offline, pass `--archive` with the exact
[upstream ZIP](https://codeload.github.com/microsoft/TokenEconomizer/zip/7cdeb264383e9600445b1d86a6d5a4304a540ead).
The build requires only Python's standard library. It writes the marketplace
to the requested location and leaves installation and hook trust to Codex.

## Review the adaptation locally

```powershell
python -I -S -B integrations/tokeneconomizer/materialize.py --diff
```

`--diff` compares the verified upstream package inputs with the transformed
template before the local Python binding. It prints a unified diff without
writing files. It also accepts `--archive` and runs on Python 3.11+ outside
Windows. Keep any saved review diff outside this checkout because it includes
upstream context and removed source lines.

Manifest entries use `[start, remove_count, replacements]`. The start is a
one-based line in the original file. Each replacement is a new line of text, a
one-based reference to an unchanged original line, or an inline edit
`[original_line, column, remove_count, text]`. Inline edit columns count Unicode
characters from zero. These coordinates refer to the pinned upstream revision.

## Install and review hooks

1. Register the source with `codex plugin marketplace add "$marketplace"`.
2. Open `/plugins` in Codex and install TokenEconomizer from
   `tokeneconomizer-codex-windows`. On CLI builds that expose `plugin add`, you can
   also run `codex plugin add "tokeneconomizer@tokeneconomizer-codex-windows"`.
   Choose one TokenEconomizer installation per Codex profile to avoid duplicate
   handlers.
3. In a new session, open `/hooks` and review the exact commands and their source.
   The plugin registers `SessionStart`, `UserPromptSubmit`, `Stop` and
   `SessionEnd`. Confirm that `PostToolUse` is absent for this plugin. Trust the
   reviewed definitions manually. In the desktop app use **Settings → Hooks**.
4. Start a fresh session to initialize local state, then use the plugin's
   `status` skill to confirm that its CLI can read the repository's state.

[Codex plugin installation](https://developers.openai.com/plugins/build/plugins)
and [hook review and trust](https://learn.chatgpt.com/docs/hooks).

## Test Windows hook transport

```powershell
python -I -S -B integrations/tokeneconomizer/test_windows_hooks.py $marketplace
```

The smoke check starts PowerShell 7 with temporary state. To exercise Windows
PowerShell 5.1, repeat the command with `--shell powershell.exe`. Both variants
use a [hidden process as in Codex](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/hooks/src/engine/command_runner.rs#L523-L530).
The Windows commands resolve paths and check the Python executable through
.NET, so these steps work with module autoload disabled. The check runs each of the
four registered commands with direct stdin and with the
[Codex 0.179.0 environment pipeline](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/hook_environment_executor.rs#L255-L272).
It checks that a transcript path containing Unicode survives both transports,
that a missing plugin root fails, and that Python's exit status passes through.
It covers the default console encoding and sets code page 65001 in a separate,
hidden process to test UTF-8 consoles.
For piped input the command starts Python with its own standard input stream.
It writes the single JSON line using the original console reader's encoding
and closes the stream so Python sees EOF while Codex's pipe stays open. It
forwards stdout, stderr and the Python exit status. Windows PowerShell's .NET
Framework can insert a single byte order mark when opening a UTF-8 stream,
which the hook accepts. The environment pipeline depends on PowerShell being
able to read and return those bytes without loss.
In particular, CP932 can lose UTF-8 bytes before the hook starts. In a
separate PowerShell console try `chcp.com 65001`, repeat the smoke check
above and start Codex from the same console. Check non-ASCII paths in the
target host separately if it starts its own shell.

## Differences from upstream

- The Windows hook commands use the selected Python executable with `-I -S`.
  The Codex bootstrap imports the bundled library and ignores `TE_CORE_PATH`.
  Detached workers receive a limited environment.
- `PostToolUse` is omitted from registration, so the plugin does not run on
  every tool result. The remaining hooks support local accounting and
  repository facts. LoopGuard coverage is reduced.
- Codex model side calls are disabled for the proposer and judge, including
  local model routes. The feedback module is excluded from the package.
- Tool pruning defaults to proposals when configured as `auto`. Changes to a
  project's Codex configuration still require explicit `toolprune apply` or
  `toolprune restore`.
- The adapter retains the Windows file-locking fixes and Codex session ownership
  checks from the local adaptation. At runtime the plugin reads local Codex
  rollouts and writes its state under `~/.tokeneconomizer-codex-windows` by
  default. `TOKENECONOMIZER_HOME` overrides that location. Keep this data
  outside shared checkouts.

## Check for upstream updates

```powershell
git ls-remote https://github.com/microsoft/TokenEconomizer.git HEAD
```

Compare the returned revision with the pin above. For a new revision, review
the upstream diff and MIT notice, update the adaptation coordinates, regenerate
and check the digests, and build and test in a new directory and an isolated Codex profile.
The installer stays pinned until its reviewed inputs are deliberately updated.
Review the changed hooks in `/hooks` after installing the updated build.

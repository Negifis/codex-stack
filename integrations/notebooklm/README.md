# NotebookLM-style local continuity for Codex

The optional hooks keep short, marked project notes across Codex sessions. At
startup, Codex receives a short note explaining how to look up past work. At the
end of a turn, the Stop hook can save one capsule from the final assistant
message. Search runs on demand against the local project database.

## Try it in a separate Codex profile

Use Python 3.11 or later with the standard library's `sqlite3` module, and a
Codex version that supports [lifecycle hooks](https://learn.chatgpt.com/docs/hooks).
Run the commands below from the root of this checkout. Substitute the absolute
path to a project you want to register. Pick a fresh profile directory outside
any checkout. On Windows, use PowerShell 7 and paths without percent signs,
exclamation marks or double quotes. The Windows override accepts JSON from
standard input both directly and via the [Codex PowerShell pipeline](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/hook_environment_executor.rs#L256-L272).
The generic Windows command supports the cmd.exe fallback. The override uses
the input code page for its native pipe within a script block. It selects
BOM-free UTF-8 for code page 65001 and leaves the global console settings alone.
The Windows tests exercise both PowerShell 7
and Windows PowerShell 5.1 with a UTF-8 project path and receipt.

On some Windows code pages, including CP932, the host can lose part of a
UTF-8 message before the hook receives it. An exit code of zero then does
not guarantee the note was stored. In a separate PowerShell console run
`chcp.com 65001`, then `python -B -m unittest discover -s integrations/notebooklm`
from this checkout. Launch Codex from that console and check a sample
non-ASCII note using `recall` before relying on these hooks. A desktop host
can have its own encoding. Check it independently.

PowerShell

```powershell
$notebookProfile = Join-Path ([Environment]::GetFolderPath("UserProfile")) ".codex-notebook-local"
$notebookProject = (Resolve-Path -LiteralPath "../your-project").Path
python integrations/notebooklm/local_memory.py install --profile $notebookProfile
$notebookScript = Join-Path $notebookProfile "notebooklm-local/local_memory.py"
python $notebookScript register $notebookProject
$previousCodexProfile = $env:CODEX_HOME
try {
    $env:CODEX_HOME = $notebookProfile
    codex -C $notebookProject
} finally {
    $env:CODEX_HOME = $previousCodexProfile
}
```

POSIX shell

```sh
notebook_profile="$HOME/.codex-notebook-local"
notebook_project="/absolute/path/to/your-project"
python3 integrations/notebooklm/local_memory.py install --profile "$notebook_profile"
notebook_script="$notebook_profile/notebooklm-local/local_memory.py"
python3 "$notebook_script" register "$notebook_project"
CODEX_HOME="$notebook_profile" codex -C "$notebook_project"
```

The installer creates a profile-local script and `hooks.json`. It exits if
`hooks.json` or the module directory already exists. The hook definitions
reference the Python executable and script by absolute path so they work from
project subdirectories. Run the installer separately on each machine.

Use `/hooks` in the isolated Codex session to review and trust the
`SessionStart` and `Stop` commands. Start a new session to see the startup
card. Follow Codex's usual sign-in flow if the isolated profile requires it.
If enterprise policy or the sandbox denies a hook or filesystem access, retain
those settings.

## Save and recall a capsule

Ask Codex to end a turn with an explicit one-line note, for example

```text
[memory-capsule] Run the widget integration tests before regenerating fixtures.
```

The marker must start the last nonblank line of the final assistant message.
This hook writes only the marked text and a UTC timestamp. The optional
`register <project> --gate-receipts` form also accepts existing standalone
`[gate]` receipts for that project. Running `register` again without that
option returns the project to explicit capsule markers only.

From the registered project directory or a subdirectory, run this using
the installed script path from setup.

```text
python <installed-script-path> recall "widget integration"
```

Recall emits up to five JSON results ranked by matching case-insensitive words
and recency. A project retains its 200 most recent unique capsules. Use
`python <installed-script-path> disable <project>` to disable both hooks and
recall for a registered directory while retaining its capsules. Nested
registrations take precedence over their parent. A disabled nested
registration also prevents fallback to a registered parent. Independent
checkouts and worktrees have independent registrations.

Each capsule is limited to 600 characters. Write notes suitable for your local
profile. The filter rejects several common credential formats, and you should
exclude sensitive information from marked lines. The SQLite database lives
under `notebooklm-local/` in the selected profile and uses that profile's file
access controls. It stores plaintext capsule content. Keep the profile
directory outside version control.

## Provenance and scope

- The installer, hooks, and local search are original Codex Stack code. They
  reimplement selected behavior of a local Codex-to-NotebookLM workflow and
  start with an empty database. The commands use Python's standard library and
  Codex's public hook contract. SessionStart returns a static recall hint.
  Capsule text is returned only by an explicit recall command.
- The external workflow uses the upstream `notebooklm-mcp-cli` package, which
  provides the `nlm` CLI and `notebooklm-mcp` server. The published module
  works independently and contains no package code or connector setup.
  [Upstream source](https://github.com/jacob-bd/gemini-notebook-mcp-cli) ·
  [PyPI package](https://pypi.org/project/notebooklm-mcp-cli/)
- The external service is Google's Gemini Notebook, formerly NotebookLM.
  This local module does not sign in, create or bind notebooks, read
  transcripts, import prior stores, or synchronize data with the service.
  [Google product](https://notebook.google/) ·
  [Google documentation](https://support.google.com/gemininotebook/)

## Test

```sh
python -B -m unittest discover -s integrations/notebooklm -v
```

Tests invoke the installer and hooks in temporary profiles and use synthetic
capsules. They require neither Codex sign-in nor a Gemini Notebook account.

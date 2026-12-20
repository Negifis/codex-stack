---
name: structural-code-tools
description: "Use structural search, TypeScript symbols and diagnostics to answer code questions."
---

# structural-code-tools

Use rg for literal names and ast-grep for syntax. Preview matches and the diff before rewriting. For the optional read-only LazyCodex integration, confirm CODEX_HOME points to the installed profile. Check status at the project root.

PowerShell

```powershell
python -I -S -B (Join-Path $env:CODEX_HOME 'stack/lsp/lsp.py') status
```

POSIX shell

```sh
python3 -I -S -B "$CODEX_HOME/stack/lsp/lsp.py" status
```

Available commands are symbols and diagnostics with a path, or goto_definition, find_references and prepare_rename with a path, a one-based line and a zero-based UTF-16 column. Use the project compiler and tests to settle correctness.

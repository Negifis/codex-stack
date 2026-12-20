---
name: local-windows-tooling
description: "Use before work in Windows shells, local paths and desktop tooling."
---

# local-windows-tooling

Use PowerShell 7. Check Get-Command before invoking rg, git or node. Use native executables and quoted absolute paths when resolution is ambiguous. Use -LiteralPath and check the resolved target before moving files. Avoid translating delete commands between shells. Check exit codes. Pass complex scripts through stdin to an authorized interpreter, without reinterpreting their contents.

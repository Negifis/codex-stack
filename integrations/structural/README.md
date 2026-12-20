# Structural code tools

The optional language-server adapter handles TypeScript and JavaScript symbol
lookups and diagnostics. It runs the standalone LSP component from
[LazyCodex v5.1.89](https://github.com/code-yeongyu/lazycodex/releases/tag/v5.1.89)
at commit `700662cf396c513ee324c3e9df12b62a4c89413d`. The installer verifies
the upstream JavaScript and MIT license by SHA-256, then keeps them in the
selected local profile. The tracked npm manifests contain the pinned package
references and registry integrity values.

## Install

Use Python 3.11 or later and Node.js 22.22.2 or later with npm. From this
checkout, set `$stackHome` to an existing Codex profile directory and run:

```powershell
python -I -S -B integrations/structural/install.py --profile $stackHome
$lsp = Join-Path $stackHome 'stack/lsp/lsp.py'
```

The installer creates a new `stack/lsp` directory in that profile. It uses
[npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/) with
`--ignore-scripts` and an isolated npm configuration and cache. Packages come
from the public npm registry. Pass `--node` to select an installed Node
executable explicitly. If npm is installed separately, pass `--npm-cli` with
the path to its `npm-cli.js` entry point. The adapter records the selected Node
executable locally. Changing its location requires a new installation.

The pinned packages are [TypeScript 5.9.3](https://github.com/microsoft/TypeScript/releases/tag/v5.9.3)
and [TypeScript Language Server 6.1.0](https://github.com/typescript-language-server/typescript-language-server/releases/tag/v6.1.0),
both under Apache-2.0. Use the project's own compiler and tests to validate
changes when its TypeScript version differs.

## Query a trusted checkout

Run the command from the root of the intended repository or worktree. Pass an
existing TS or JS file under that directory. Use one-based lines and zero-based
UTF-16 columns.

```powershell
python -I -S -B $lsp status
python -I -S -B $lsp goto_definition src/example.ts 12 8
python -I -S -B $lsp find_references src/example.ts 12 8
python -I -S -B $lsp symbols src/example.ts
python -I -S -B $lsp prepare_rename src/example.ts 12 8
python -I -S -B $lsp diagnostics src/example.ts
```

The adapter exposes read-only requests for a single file, starts the pinned
Node.js tooling on demand, ignores project LazyCodex LSP configuration and
disables automatic type acquisition. `prepare_rename` checks whether a symbol
can be renamed. The server still reads the checkout's TypeScript or JavaScript
project configuration and imports under the current shell's permissions.

For AST-shaped matches or rewrite previews, install
[ast-grep](https://ast-grep.github.io/guide/quick-start.html) separately.

## Check for updates

```powershell
git ls-remote --tags https://github.com/code-yeongyu/lazycodex.git
```

Review the upstream release and immutable source before changing the pin.
Verify the new artifact and license checksums, review the dependency lock and
test a fresh installation in a separate profile. Installed profiles stay on the
selected versions until explicitly rebuilt.

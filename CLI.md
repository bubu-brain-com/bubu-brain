# Command-line guide

> Version scope: legacy Microstack 2.5.53 / CTL 0.3.0. Do not reuse its directory layout or commands for the 0.4.0-dev.4 prerelease. See [current release and checksums](docs/releases/1.6.15/release-1.6.15.md).

[Install and start](README.md#quick-start) · [REST API](REST_API.md) · [Upgrade](QUICKSTART.md)

Run the repository helpers from the checkout. Run the native commands below from the extracted package root. The server stays open in terminal 1. Use terminal 2 for administration under the same OS account.

| Program | Role |
|---|---|
| microstack/umem-core | Kernel 2.5.53 serving the local data directory |
| microstack/bubu-ctl | CTL 0.3.0 for init, doctor, info, activate, deactivate and update |
| bubu-activate | Online activation and seat release, version 0.3.3 |

Windows filenames end in .exe. Run a program with --help to inspect its options. Only run init for a fresh profile. Keep ctl.env and data together.

## Controller and activation-client reference

Command names and option spelling below were verified against the Windows executables inside the published Microstack 2.5.53 / CTL 0.3.0 bundle using `--version`, `--help` and `help COMMAND` only. This confirms the command-line parser, not the success of an operation, a license grant, or other platform builds. On other platforms inspect the matching executable's help before use.

| CTL command | Options / action |
| --- | --- |
| `init` | `--port <PORT>` (default 18791), `--json`; only for a new profile |
| `doctor` | `--json`; health and configuration check |
| `info` | `--json`; reports effective license tier, limits and usage |
| `activate <KEY>` | `--grant <GRANT>` (or `@file`), `--json`; `-` reads the key from stdin |
| `deactivate` | `--json`; local license deactivation, not the online seat release |
| `update [check]` | `--binary <BINARY>` (compare local binary hash), `--platform <PLATFORM>`, `--json`; check is the default action |

The `update` help also lists an `apply` action. Its behavior and platform support were not exercised in this check. Do not treat it as an automatic upgrade procedure. Follow the [upgrade guide](QUICKSTART.md) and release-specific instructions. `--version` and `--help` are global controller options. The `help COMMAND` subcommand displays command-specific syntax.

The controller uses the selected profile configuration (`BUBU_CTL_CONFIG`). `--port` belongs to `init`, not `activate`. The separate `bubu-activate` client accepts a positional key (or `-` for stdin), `--base-dir <BASE_DIR>` (default `./data`), `--kernel <KERNEL>` (default `http://127.0.0.1:18791`), `--token <TOKEN>`, `--grant-only` and `--release`. Only the activation client exposes these latter connection/grant options. Keep the token and license key private.

## Activation

The examples assume the repository helpers and port 18920. Substitute your actual profile path and port if different. Use a private terminal without tracing or recording. The license key goes through standard input. The internal token can be visible in local process arguments. Never paste either secret into a support report.

### Windows · PowerShell 7

~~~powershell
Set-Location (Join-Path $HOME 'bubu-microstack') -ErrorAction Stop
$env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
$line = @(Get-Content -LiteralPath $env:BUBU_CTL_CONFIG | Where-Object { $_ -cmatch '^BUBU_CTL_TOKEN=.+' })
if ($line.Count -ne 1) { throw 'Check ctl.env' }
$token = $line[0].Split('=', 2)[1]
try {
    ./microstack/bubu-ctl.exe doctor --json
    if ($LASTEXITCODE) { throw 'Check the running server' }
    Read-Host 'License key' -MaskInput | ./bubu-activate.exe - --base-dir "$PWD/data" --kernel http://127.0.0.1:18920 --token $token
    if ($LASTEXITCODE) { throw 'Activation failed' }
    ./microstack/bubu-ctl.exe info --json
} finally {
    Remove-Variable token,line -ErrorAction SilentlyContinue
}
~~~

### Linux, macOS and Android · Bash

~~~bash
(
  set -eu
  cd "$HOME/bubu-microstack"
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  ./microstack/bubu-ctl doctor --json
  [ "$(grep -c '^BUBU_CTL_TOKEN=' ctl.env)" = 1 ] || exit 1
  token=$(sed -n 's/^BUBU_CTL_TOKEN=//p' ctl.env)
  [ -n "$token" ] || exit 1
  read -rs -p 'License key: ' key
  echo
  printf '%s' "$key" | ./bubu-activate - --base-dir "$PWD/data" --kernel http://127.0.0.1:18920 --token "$token"
  ./microstack/bubu-ctl info --json
)
~~~

Confirm the effective license and limits in info. Stop terminal 1 with Ctrl+C, restart with the same profile and run status again. Repeating activation is unnecessary for a normal restart.

## Grant file alternative

For separated administration, the helper accepts the key on stdin with the positional dash and --base-dir followed by the same data directory and --grant-only. This contacts the server and can allocate a seat. Save stdout only to a private file with no BOM. Check the exit status before using the file. Select the same controller configuration via `BUBU_CTL_CONFIG`. The installed controller exposes `activate - --grant "@grant.txt"` (key from stdin) or `activate <KEY> --grant "@grant.txt"` (key in process arguments). It does not expose `--port` or `--token` on `activate`; the separate activation client accepts those connection details as described above. Prefer stdin in a private terminal. Remove the temporary transfer file after success. Preserve the installation files in data.

## Release a seat

Only use this procedure to retire an installation. Keep your key and data directory available until both steps succeed. From the package root with BUBU_CTL_CONFIG set, run the following in Bash.

~~~bash
(
  set -eu
  cd "$HOME/bubu-microstack"
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  read -rs -p 'License key: ' key
  echo
  ./microstack/bubu-ctl deactivate
  printf '%s' "$key" | ./bubu-activate - --base-dir "$PWD/data" --release
)
~~~

In PowerShell 7, from the package root with the same profile selected, run the following.

~~~powershell
./microstack/bubu-ctl.exe deactivate
if ($LASTEXITCODE -eq 0) {
    Read-Host 'License key' -MaskInput | ./bubu-activate.exe - --base-dir "$PWD/data" --release
}
~~~

Local deactivation and server seat release are separate operations. Confirm the release response before deleting the installation. If the result is uncertain, preserve the profile and contact [support](SUPPORT.md).

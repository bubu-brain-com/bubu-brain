# Command-line guide

[Install and start](README.md#quick-start) · [REST API](REST_API.md) · [Upgrade](QUICKSTART.md)

Run the repository helpers from the checkout. Run the native commands below from the extracted package root. The server stays open in terminal 1. Use terminal 2 for administration under the same OS account.

| Program | Role |
|---|---|
| microstack/umem-core | Kernel 2.5.53 serving the local data directory |
| microstack/bubu-ctl | CTL 0.3.0 for init, doctor, info, activate and deactivate |
| bubu-activate | Online activation and seat release, version 0.3.3 |

Windows filenames end in .exe. Run a program with --help to inspect its options. Only run init for a fresh profile. Keep ctl.env and data together.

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

For separated administration, the helper accepts the key on stdin with the positional dash and --base-dir followed by the same data directory and --grant-only. This contacts the server and can allocate a seat. Save stdout only to a private file with no BOM. Check the exit status before using the file. CTL accepts the key as a positional argument followed by --grant "@grant.txt", --port and --token. Use the activate subcommand. This exposes the key in process arguments. Prefer the standard-input flow above on shared systems. Remove the temporary transfer file after success. Preserve the installation files in data.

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

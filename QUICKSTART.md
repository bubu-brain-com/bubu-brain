# From ZIP to a local status check

## 1. Check the download

Download one [platform ZIP](README.md) and [SHA256SUMS.txt](SHA256SUMS.txt) into an empty folder. Compare the entire hash with the line for that exact filename. Stop on mismatch.

| Shell | Command |
| --- | --- |
| Linux or Termux | `sha256sum *.zip` |
| macOS | `shasum -a 256 *.zip` |
| PowerShell | `Get-FileHash *.zip -Algorithm SHA256` |

Extract all files to a private directory. Read `README.txt` for platform signature checks, `legal/SOFTWARE-LICENSE.txt`, `legal/ACTIVATION-PRIVACY.txt` and `THIRD-PARTY-NOTICES.txt`. A checksum alone does not establish publisher identity.

## 2. Initialize once

Use a fresh OS profile if you already have a controller configuration. Pick an unused local port and a new private data directory. Both terminals must use the same OS profile and package directory. Keep the generated ctl.env and initialization output private.

**Linux, macOS or Termux** — run in a Bash terminal inside the extracted folder. On Android use Termux home storage.

```bash
chmod +x bubu-ctl umem-core
./bubu-ctl init --port 18920 --json
```

**Windows PowerShell**

```powershell
.\bubu-ctl.exe init --port 18920 --json
```

## 3. Start the server

At the hidden prompt enter only the value of BUBU_CTL_TOKEN from the generated ctl.env. Keep this terminal open. The examples create a new directory and bind to loopback.

```bash
export UMEM_HOST=127.0.0.1 UMEM_PORT=18920
export UMEM_BASE_DIR="$HOME/bubu-memory-18920"
mkdir -m 700 "$UMEM_BASE_DIR" &&
  read -rsp 'Controller token: ' UMEM_INTERNAL_TOKEN &&
  export UMEM_INTERNAL_TOKEN && ./umem-core
unset UMEM_INTERNAL_TOKEN
```

```powershell
$env:UMEM_HOST = '127.0.0.1'
$env:UMEM_PORT = '18920'
$env:UMEM_BASE_DIR = Join-Path $HOME 'bubu-memory-18920'
New-Item -ItemType Directory -Path $env:UMEM_BASE_DIR -ErrorAction Stop | Out-Null
$secret = Read-Host 'Controller token' -AsSecureString
try {
    $env:UMEM_INTERNAL_TOKEN = [Net.NetworkCredential]::new('', $secret).Password
    .\umem-core.exe
} finally {
    Remove-Item Env:UMEM_INTERNAL_TOKEN -ErrorAction SilentlyContinue
}
```

## 4. Check the connection

In terminal two run `./bubu-ctl info --json` or `.\bubu-ctl.exe info --json`. A successful JSON status response confirms that the controller can reach the server. Explore `bubu-ctl --help` and `bubu-ctl help COMMAND` using the same executable path.

- **Connection refused** — check terminal one and match the configured port.
- **Authentication failed** — check that the token belongs to this profile and instance. Never post it.
- **Directory already exists** — for a restart, reuse the intended data directory and skip initialization and directory creation. For an independent instance, use a fresh profile, port and path.

Stop with Ctrl+C before backing up the data directory. Keep the configuration and backup private. Before an upgrade, retain the previous ZIP and a stopped-server backup.

# BUBU Brain Microstack

**Self-hosted memory for AI agents, managed from the command line.**

[CLI guide](CLI.md) · [REST API](REST_API.md) · [Quick start](#short-commands) · [Download for your platform](#native-downloads) · [Latest release](https://github.com/bubu-brain-com/bubu-brain/releases/latest) · [Verify a package](VERIFICATION.md) · [Troubleshooting](QUICKSTART.md)

Keep a searchable record of the messages your application chooses to save. A support agent, for example, can retrieve an earlier decision by keyword after a session ends. Native storage and keyword search require no LLM or embeddings.

| Component | Purpose |
| --- | --- |
| `umem-core` · Rust kernel 2.5.49 | Runs the local server and stores an append-only message history. |
| `bubu-ctl` · CLI 0.3.0 | Initializes access, checks server health and reports license usage. |
| Your integration | Sends messages and queries to the server. CTL has no `save` or `recall` commands. |

This repository distributes **prebuilt binaries** with setup scripts and verification tools. The kernel and CLI are proprietary. Each platform ZIP includes both programs, the software terms and third-party notices. For graphical administration, a gateway and HTTPS proxy, see the [full application](https://bubu-brain.com/#downloads).

## Choose the right interface

| Goal | Start here | First evidence |
| --- | --- | --- |
| Run a local memory server | [Install the Microstack](#short-commands) | The kernel stays running in terminal 1. |
| Check configuration and license usage | [CTL reference](CLI.md) | Both checks exit successfully and return JSON. |
| Store a message and find it again | [REST walkthrough](REST_API.md#first-request) | A write receipt and an exact lookup agree on the content. |
| Connect an MCP client over HTTPS | [Full application](https://bubu-brain.com/#technical-reference) | The agent can list the tools allowed by its profile. |
| Store files and review code | [BUBU DATA](https://github.com/bubu-brain-com/bubu-data) | A separately scoped DATA agent can see its workspace. |

## Quick start

Use two terminals in the same user account. Start in a private, non-synced home directory with port **18920** free. These commands use [GitHub CLI](https://cli.github.com/) to download a pinned release. Sign in with `gh auth login` if needed. Prefer a manual install? [Download a ZIP](#native-downloads) and follow the [manual setup](QUICKSTART.md). No compiler is required.

### Short commands

On Windows use PowerShell 7. On Linux use x86-64. For Android ARM64, use Termux and run `pkg install git gh unzip coreutils`. With Git and GitHub CLI installed, clone once and run the helper for your shell. Installation verifies the ZIP before extraction. To review the bundled license and notices before launch, run the install and start commands separately. The helper uses the same steps as the expanded commands below.

See [verification by platform](VERIFICATION.md) for the scope of the package and runtime checks.

**PowerShell 7** / terminal 1

```powershell
gh repo clone bubu-brain-com/bubu-brain && cd bubu-brain &&
    pwsh -File ./microstack.ps1 install && pwsh -File ./microstack.ps1 start
```

**Bash** / terminal 1 on Linux, macOS or Android with unzip and sha256sum or shasum

```bash
gh repo clone bubu-brain-com/bubu-brain &&
  cd bubu-brain &&
  bash microstack.sh install &&
  bash microstack.sh start
```

**Terminal 2** / from inside the cloned repository

| Shell | Check status | Restart after Ctrl+C |
| --- | --- | --- |
| PowerShell 7 | `pwsh -File ./microstack.ps1 status` | `pwsh -File ./microstack.ps1 start` |
| Bash | `bash microstack.sh status` | `bash microstack.sh start` |

If status succeeds, continue to the [first REST request](#memory-server-rest-api). Skip the expanded setup below. Both paths use the same installation folder.

### Windows PowerShell

Use the copy button on each block. Keep `$env:` attached to the variable name and use the exact port string `18920` without spaces.

**1. Download once.** The hash check runs before extraction. An existing installation stops the command.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $root = Join-Path $HOME 'bubu-microstack'
    $zip = 'BUBU-CTL-0.3.0-kernel-2.5.49-windows-x86_64-docs-r1.zip'
    $expected = '24e3c84644bc8c9c37d32c580fc3d861aec65ffe165344346f212d9cf546c74c'
    if (Test-Path $root) { throw 'Directory exists. Use step 2 to restart.' }
    New-Item -ItemType Directory -Path $root | Out-Null
    gh release download v2.5.49-ctl.0.3.0-docs-r1 -R bubu-brain-com/bubu-brain -p $zip -D $root
    if ($LASTEXITCODE) { throw 'Download failed' }
    $file = Join-Path $root $zip
    if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $expected) { throw 'SHA-256 mismatch' }
    Expand-Archive -LiteralPath $file -DestinationPath $root
}
```

**2. Start or restart in terminal 1.** Review the extracted README and legal notices before first use. Leave this terminal open.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location (Join-Path $HOME 'bubu-microstack')
    $env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
    $env:UMEM_BASE_DIR = Join-Path $PWD 'data'
    $env:UMEM_HOST = '127.0.0.1'
    $env:UMEM_PORT = '18920'
    if (!(Test-Path $env:BUBU_CTL_CONFIG)) {
        if (Test-Path $env:UMEM_BASE_DIR) { throw 'Restore the original ctl.env first' }
        .\bubu-ctl.exe init --port 18920 --json | Out-Null
        if ($LASTEXITCODE) { throw 'Initialization failed' }
    }
    $line = @(Get-Content $env:BUBU_CTL_CONFIG | Where-Object { $_ -match '^BUBU_CTL_TOKEN=.+' })
    if ($line.Count -ne 1) { throw 'Invalid ctl.env' }
    try {
        $env:UMEM_INTERNAL_TOKEN = $line[0].Split('=', 2)[1]
        .\umem-core.exe
    } finally {
        Remove-Item Env:UMEM_INTERNAL_TOKEN -ErrorAction SilentlyContinue
    }
}
```

**3. Check in terminal 2.**

```powershell
Set-Location (Join-Path $HOME 'bubu-microstack') -ErrorAction Stop
$env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
.\bubu-ctl.exe doctor --json
.\bubu-ctl.exe info --json
```

### Linux, macOS and Android

Use Bash with `gh`, `unzip` and either `sha256sum` or `shasum`. In Termux, install prerequisites with `pkg install git gh unzip coreutils` and work inside Termux home. On Apple Silicon use a native terminal. On Linux the script chooses GNU for glibc and static musl otherwise.

**1. Download once.** The script checks the OS, CPU and full SHA-256 before extraction.

```bash
(
  set -eu
  umask 077
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) target=macos-arm64; hash=a7294240bb664238254b2699ca25284841c55cc4845e73d22d6b0f6a2eb55735 ;;
    Darwin-x86_64) target=macos-x86_64; hash=569aa0a2f26fe404757611ed87070698aa3068936b0e4b15f8a7801c6109604b ;;
    Linux-x86_64)
      if getconf GNU_LIBC_VERSION 2>/dev/null | grep -q glibc; then
        target=linux-x86_64; hash=1fb01beb288576d7b57ffe6b9768432d3839a8e4986d8f5fa2ddced440b84f8f
      else
        target=linux-x86_64-musl-static; hash=595be1385515160a4ec9e47ed0e8cf9e4e7360b576935dc3430a9cbfe6787f30
      fi ;;
    Linux-aarch64|Android-aarch64)
      [ -n "${ANDROID_ROOT:-}" ] || { echo 'Linux ARM64 is not built. This ARM64 target requires Android/Termux.'; exit 1; }
      target=android-aarch64; hash=61ba1c2dc0f75e85714f5559d0d88e704392135606d6f6b1b6297383aa0b9ccf ;;
    *) echo 'Unsupported platform'; exit 1 ;;
  esac
  mkdir "$HOME/bubu-microstack"
  cd "$HOME/bubu-microstack"
  case "$target" in macos-*) suffix="" ;; *) suffix="-docs-r1" ;; esac
  zip="BUBU-CTL-0.3.0-kernel-2.5.49-$target$suffix.zip"
  gh release download v2.5.49-ctl.0.3.0-docs-r1 -R bubu-brain-com/bubu-brain -p "$zip"
  if command -v sha256sum >/dev/null; then
    actual=$(sha256sum "$zip")
  else
    actual=$(shasum -a 256 "$zip")
  fi
  [ "${actual%% *}" = "$hash" ] || { echo 'SHA-256 mismatch'; exit 1; }
  unzip -q "$zip"
  chmod 700 bubu-ctl umem-core
)
```

**2. Start or restart in terminal 1.** Read README.txt and the legal notices first.

```bash
(
  set -eu
  umask 077
  cd "$HOME/bubu-microstack"
  export BUBU_CTL_CONFIG="$PWD/ctl.env" UMEM_BASE_DIR="$PWD/data"
  export UMEM_HOST=127.0.0.1 UMEM_PORT=18920
  if [ ! -f "$BUBU_CTL_CONFIG" ]; then
    [ ! -e "$UMEM_BASE_DIR" ] || { echo 'Restore the original ctl.env first'; exit 1; }
    ./bubu-ctl init --port 18920 --json >/dev/null
  fi
  token=$(sed -n 's/^BUBU_CTL_TOKEN=//p' "$BUBU_CTL_CONFIG")
  [ -n "$token" ] || { echo 'Invalid ctl.env'; exit 1; }
  export UMEM_INTERNAL_TOKEN="$token"
  exec ./umem-core
)
```

**3. Check in terminal 2.**

```bash
(
  cd "$HOME/bubu-microstack" || exit 1
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  ./bubu-ctl doctor --json && ./bubu-ctl info --json
)
```

### What success looks like

`doctor` returns JSON with `kernel` and `license`. The `info` response includes `tier`, `limits` and `usage`. Check the exit status as well as the response. This confirms management access. It does not exercise a memory write or recall.

Stop with **Ctrl+C** in terminal 1. Repeat steps 2 and 3 to restart. Keep `ctl.env` and `data/` private and together. See [operations and recovery](QUICKSTART.md) before upgrading.

## Native downloads

**Linux ARM64 is not built for this release.** Linux packages require x86-64. The aarch64 package targets Android/Termux only. For Apple Silicon use macOS ARM64.

Choose one ZIP. GitHub's automatic source archives contain documentation and tooling only. The short hashes identify files. Always compare the [full SHA-256](SHA256SUMS.txt).

| Platform | Package | Size | SHA-256 prefix |
| --- | --- | ---: | --- |
| Windows x64 | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-windows-x86_64-docs-r1.zip) | 4.52 MiB | `24e3c84644bc` |
| macOS / Apple Silicon | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-macos-arm64.zip) | 3.44 MiB | `a7294240bb66` |
| macOS / Intel | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-macos-x86_64.zip) | 4.23 MiB | `569aa0a2f26f` |
| Linux x64 / GNU | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-linux-x86_64-docs-r1.zip) | 3.99 MiB | `1fb01beb2885` |
| Linux x64 / static musl | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-linux-x86_64-musl-static-docs-r1.zip) | 3.99 MiB | `595be1385515` |
| Android ARM64 / Termux | [ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0-docs-r1/BUBU-CTL-0.3.0-kernel-2.5.49-android-aarch64-docs-r1.zip) | 3.64 MiB | `61ba1c2dc0f7` |

## Memory Server REST API

With the server running, open a second terminal in the repository root. Check health and search without writing data (Python 3.10+, use python3 on Unix).

```sh
python rest_client.py health
python rest_client.py recall "release decision" --historical
```

[Direct HTTP guide](REST_API.md) | [Python example](rest_client.py) | [Write a session](REST_API.md#write-a-session) | [Bounded recall](REST_API.md#bite-to-rebite)

The guide covers authentication, tenant selection, safe retries, lookup by ID and ledger verification. No external skill is required.

## BITE-to-ReBITE

A search result tells you where to look. The surrounding conversation tells you what actually happened.

**Why did we decide against Redis?** In this fictional example, the only message containing Redis is a proposal at 09:47 UTC. At 10:03 the team raises the cost of operating another service. At 10:21 someone proposes PostgreSQL. At 10:26 the owner approves that alternative.

1. Find an anchor with `GET /recall?q=Redis&limit=5`. Keep the timestamp, session and full entry hash.
2. Keep the query and scope. Check the next 30 minutes and the preceding hour. With fewer than eight relevant unique hits, extend the lookback to two hours and then five.
3. Check what is missing. The forward interval ends at 10:17. Extending the lookback cannot find a later approval. With authorized chronological access, inspect the next interval in that thread, including replies without the keyword. Otherwise report that the outcome remains unverified.

The [REST guide](REST_API.md#bite-to-rebite) covers the standard query path. A compatible MCP client uses its advertised recall tool and connection scope. Additional time routes depend on the server. Keep source records, interpretation and gaps distinct.

[Read the workflow](https://github.com/bubu-brain-com/skills/tree/main/skills/bubu-brain-recall-workflow) or install it in a compatible agent.

```sh
npx skills add bubu-brain-com/skills --skill bubu-brain-recall-workflow
```

## Integrations

- [BUBU Brain REST API skill](https://github.com/bubu-brain-com/skills/blob/main/skills/umem-rust-core-rest-api/SKILL.md) documents how agents can work with the memory kernel. For a direct integration, start with the [native HTTP contract](REST_API.md).
- [BUBU DATA adapter](https://github.com/bubu-brain-com/bubu-data/blob/main/adapter/README.md) shows how to associate a file version with an existing memory entry. BUBU DATA is optional.

## License and support

The binaries are proprietary. Read `legal/SOFTWARE-LICENSE.txt`, `legal/ACTIVATION-PRIVACY.txt` and `THIRD-PARTY-NOTICES.txt`. No activation key is bundled. Revision 1 corrects the release identifiers in the Windows, Linux and Android legal documents. See [verification notes](VERIFICATION.md).

[Report a problem](https://github.com/bubu-brain-com/bubu-brain/issues/new?template=package-report.md) · [Contributing](CONTRIBUTING.md) / [Security reports](SECURITY.md) / [Release history](CHANGELOG.md)

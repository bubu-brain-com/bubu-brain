# Microstack command line

**Kernel 2.5.49 · CTL 0.3.0** · [Six native packages](README.md#native-downloads) · [Setup](README.md#short-commands) · [Recovery](QUICKSTART.md)

The repository holds the setup scripts and examples. The native ZIP holds the executables. The kernel is a foreground process. The management client connects to that process and exits. Closing terminal 1 stops the server.

## Two directories, two terminals

| Location | Contents | Use |
| --- | --- | --- |
| Cloned bubu-brain repository | microstack.ps1, microstack.sh, rest_client.py, verify.py | Run the helper and Python commands here. |
| bubu-microstack in your home directory | bubu-ctl, umem-core, legal files, generated ctl.env and data/ | Run the native commands here. Keep this directory private. |

Start from the [clone commands](README.md#short-commands). In a second terminal change to the same repository. Choose one shell. Run install once, start on each launch and status while the server is running.

### Windows PowerShell 7

~~~powershell
pwsh -File ./microstack.ps1 status
if ($LASTEXITCODE -ne 0) { throw 'Check terminal 1 and ctl.env' }
python rest_client.py health
~~~

### Linux, macOS and Termux

~~~bash
bash microstack.sh status && python3 rest_client.py health
~~~

The Python example requires Python 3.10+ and the local profile. CTL works without Python. A management check alone does not establish that your application can save or retrieve memory.

## Native commands

Use these from a fresh terminal to inspect the installed binary and the same profile the helper created. Neither block initializes or replaces a profile.

~~~powershell
Set-Location (Join-Path $HOME 'bubu-microstack') -ErrorAction Stop
$env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
.\bubu-ctl.exe --version
.\bubu-ctl.exe help doctor
.\bubu-ctl.exe doctor --json
if ($LASTEXITCODE -eq 0) { .\bubu-ctl.exe info --json }
~~~

~~~bash
(
  set -e
  cd "$HOME/bubu-microstack"
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  ./bubu-ctl --version
  ./bubu-ctl help doctor
  ./bubu-ctl doctor --json
  ./bubu-ctl info --json
)
~~~

| Command | Role | Operational boundary |
| --- | --- | --- |
| --version, help COMMAND | Inspect the installed build and its flags | Local help may appear in German. |
| init | Create a connection profile | The helper runs it for a fresh installation. Restore the original profile if data already exists. |
| doctor | Check health and configuration | Inspect the exit code and the kernel and license sections. |
| info | Read the effective tier, limits and usage | Remove license identifiers before sharing output. |
| update | Check the release manifest | For upgrades follow the [backup and rollback procedure](QUICKSTART.md#restart-upgrade-and-rollback). |
| activate, deactivate | Change license state | Use the authorized licensing workflow. These are never connectivity tests. |

## Confirm persistence

On a disposable installation only, run the following from the repository. Substitute python3 on Unix.

~~~sh
python rest_client.py demo
~~~

Record the printed session and full receipt hash. The demo writes a unique message containing Orchid, checks lookup, saves a checkpoint and ends the session. Stop terminal 1 with Ctrl+C. Restart with the same profile using the start command in the [shell table](README.md#short-commands). Repeat status and run:

~~~sh
python rest_client.py recall Orchid --historical
~~~

Look for the original receipt hash in the timestamped rows. Search returns a bounded sample. On a busy server, use [lookup by full ID](REST_API.md#read-by-id-or-session) to distinguish a missing search result from a missing record. Do not rerun demo as a read check. Each run creates new records.

## Troubleshooting by layer

1. **ZIP rejected** — Compare the complete digest and exact filename against [SHA256SUMS.txt](SHA256SUMS.txt). Keep the original ZIP. The macOS filenames intentionally omit the docs-r1 suffix.
2. **Server exits** — Inspect terminal 1. Check architecture, port 18920 and directory access. Do not start a second kernel against the same directory.
3. **Status fails** — Check BUBU_CTL_CONFIG and the original ctl.env. Never print the token. The helper supplies the matching internal credential to the kernel.
4. **Status works but recall is empty** — Confirm the tenant, query, session filter and timestamp. Use [historical fallback](REST_API.md#bite-to-rebite) only for an expected older hit.
5. **MCP client cannot connect** — The standalone ZIP exposes the local kernel. Use a configured gateway for MCP. Keep the kernel bound to loopback.

For reproducible evidence, record the repository commit, release tag, OS, CPU, CLI version, ZIP digest and exit codes. Share only redacted diagnostics through [support](SUPPORT.md).

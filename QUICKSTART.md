# Install and operate the Microstack

> Version scope: legacy Microstack 2.5.53 / CTL 0.3.0. Do not reuse its directory layout or commands for the 0.4.0-dev.4 prerelease. See [current release and checksums](docs/releases/1.6.15/release-1.6.15.md).

[Choose a package](README.md#downloads) · [Verify the ZIP](VERIFICATION.md) · [Activate](CLI.md#activation)

## Fresh installation

Use the [repository helpers](README.md#quick-start) or extract a verified ZIP directly into a new private directory named bubu-microstack in your home directory. Keep the directory structure intact. The root must contain bubu-activate and a microstack directory with bubu-ctl and umem-core. On Windows all three programs have an .exe extension.

For manual extraction on Linux, macOS or Android, restore execute permissions before starting the server.

~~~bash
cd "$HOME/bubu-microstack" && chmod 700 bubu-activate microstack/bubu-ctl microstack/umem-core
~~~

Use a local filesystem that permits execution. In Termux, keep the installation in the private home directory. On macOS check the publisher and platform security prompts. If a binary is blocked, stop and [report the package](SUPPORT.md).

## Start and check

Run the matching start command from the repository directory. Leave the first terminal open. Run status from a second terminal in the same repository.

| Shell | Terminal 1 | Terminal 2 |
|---|---|---|
| PowerShell 7 | `./microstack.ps1 start` | `./microstack.ps1 status` |
| Bash | `bash microstack.sh start` | `bash microstack.sh status` |

The first start initializes ctl.env and passes its internal token to the kernel. The server uses data under the installation root. Both terminals must use the same OS account. The helpers use 127.0.0.1:18920. For an existing installation on another port, keep its launcher and set UMEM_PORT to the actual port in the REST client terminal. Update executable paths in any custom launcher.

A successful status check runs doctor and info. Confirm the kernel version and effective limits. To check application access, use the [REST walkthrough](REST_API.md#first-request) with synthetic data. To stop the foreground kernel, press Ctrl+C in terminal 1 and wait for it to exit.

## Upgrade and rollback

1. Stop the kernel. Back up the entire installation privately, including ctl.env, data and the previous ZIP. Keep the original backup unchanged.
2. Verify the new ZIP and unpack it into a separate empty directory. Review the bundled legal notices. Restore executable permissions as above using the new directory.
3. Move the old installation aside. Put the new package in its place. Restore ctl.env and the complete data directory to the package root. Preserve install.token, activation-device.id if present, and license files. Do not initialize a replacement profile.
4. Start once. Allow time for the first state save. Check status and recall a known synthetic record. Restart and confirm the same license status. If the profile is missing or the server refuses a seat, stop and consult [support](SUPPORT.md) before activating again.
5. To roll back, stop the new kernel and restore the complete matching backup. Preserve any newer data separately before restoring. Never run both installations at once.

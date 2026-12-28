# BUBU Brain Microstack

Run a local memory server for your AI application. Store a session, retrieve a message by its receipt, or search earlier conversations over the [REST API](REST_API.md).

## Downloads

**BUBU Brain 1.6.15 · Kernel 2.5.54 · Controller 0.4.0-dev.4 (prerelease)**

Choose the app for the graphical interface or the standalone controller for command-line use. [Check your platform and verify the download](docs/releases/1.6.15/release-1.6.15.md) before installing.

| Platform | App | Controller |
| --- | --- | --- |
| Windows x64 | [EXE](https://download.bubu-brain.com/releases/windows-x86_64/BUBU-Brain-1.6.15-kernel-2.5.54-windows-x86_64-Setup.exe) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/windows-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-windows-x86_64.zip) |
| Mac · Apple silicon | [PKG](https://download.bubu-brain.com/releases/macos-arm64/BUBU-Brain-1.6.15-macos-arm64-Installer.pkg) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-arm64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-macos-arm64.zip) |
| Mac · Intel | [PKG](https://download.bubu-brain.com/releases/macos-x86_64/BUBU-Brain-1.6.15-macos-x64-Installer.pkg) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-macos-x86_64.zip) |
| Linux x86-64 · glibc | [TAR.GZ](https://download.bubu-brain.com/releases/linux-x86_64/BUBU-Brain-1.6.15-kernel-2.5.54-linux-x86_64.tar.gz) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-linux-x86_64.zip) |
| Linux x86-64 · musl | [TAR.GZ](https://download.bubu-brain.com/releases/linux-x86_64-musl-static/BUBU-Brain-1.6.15-kernel-2.5.54-linux-x86_64-musl-static.tar.gz) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64-musl-static/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-linux-x86_64-musl-static.zip) |
| Android ARM64 | [APK](https://download.bubu-brain.com/releases/android-aarch64/BUBU-Brain-1.6.15-android.141-arm64.apk) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/android-aarch64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-android-aarch64.zip) |

## Previous Microstack release

The following archives, checksum list and setup instructions apply to **kernel 2.5.53, CTL 0.3.0 and activation client 0.3.3** only.

This earlier Microstack includes three native programs. Run the server with `umem-core`, inspect it with `bubu-ctl` and activate a license with `bubu-activate`.

### Archived downloads

Choose one ZIP. The [checksum list](SHA256SUMS.txt) covers the exact archives linked below. [Verify your download](VERIFICATION.md) before extracting it.

| Platform | Package | SHA-256 |
|---|---|---|
| android-aarch64 | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/android-aarch64/BUBU-CTL-0.3.0-kernel-2.5.53-android-aarch64.zip) | `2b70e9ea2233c76090ba802e29e77dd5b76ffc445bae78475ca19e4ee13a208b` |
| linux-x86_64-musl-static | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64-musl-static/BUBU-CTL-0.3.0-kernel-2.5.53-linux-x86_64-musl-static.zip) | `94cfedec017ae5d513cf0bf355caafa6ab0ca7eeaaf4f2d928d2fd8a495521af` |
| linux-x86_64 | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64/BUBU-CTL-0.3.0-kernel-2.5.53-linux-x86_64.zip) | `ed45dafbd1658dcd2e6d38382de992be2c55a416e72f39dab37c1f68f06b8d62` |
| macos-arm64 | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-arm64/BUBU-CTL-0.3.0-kernel-2.5.53-macos-arm64.zip) | `496f95d7af5761c1de5167145fe5cef7e432cb85301c0be62c2880aee1645908` |
| macos-x86_64 | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-x86_64/BUBU-CTL-0.3.0-kernel-2.5.53-macos-x86_64.zip) | `cf1a37cd3057e99f19eefa2a15ca31f8be5cf1ad7eb44d8a721aa4c750cc9b77` |
| windows-x86_64 | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/windows-x86_64/BUBU-CTL-0.3.0-kernel-2.5.53-windows-x86_64.zip) | `66238e9acc4a6eb521d73db7530f66da70d4a6e08a8537b4d9903fa0fb437d69` |

Use the GNU build on glibc Linux and the static musl build on musl systems. The Android package requires ARM64 and executable private storage. On macOS choose arm64 for Apple silicon or x86_64 for Intel.

<a id="quick-start"></a>

## Quick start: legacy Microstack 2.5.53

These helpers install the archived CTL 0.3.0 and kernel 2.5.53 only. They are not an installer for CTL 0.4.0-dev.4. For current artifacts see the release-specific download and checksum guide above. From this repository, run the commands for your shell in a new installation. The helpers download and verify your package. Already extracted it manually? See [manual setup and upgrades](QUICKSTART.md). Keep your existing configuration when upgrading.

### Windows x64 · PowerShell 7

~~~powershell
./microstack.ps1 install
# After installation succeeds, start the foreground server
./microstack.ps1 start
~~~

In a second PowerShell window in this repository, run `./microstack.ps1 status`.

### Linux, macOS and Android · Bash

Install curl and unzip. On Android use Termux and run `pkg install curl unzip coreutils`.

~~~bash
bash microstack.sh install && bash microstack.sh start
~~~

In a second terminal in this repository, run `bash microstack.sh status`.

## Next steps

- [Activate a license or release a seat](CLI.md#activation) using the same profile as the running server.
- [Write a session](REST_API.md#write-a-session) and [recall messages](REST_API.md#bite-to-rebite). A successful status check alone only confirms management access.
- [Reconstruct a decision with bounded evidence](RECALL.md). Native context profiles require deployment-specific verification.
- [Restart or upgrade](QUICKSTART.md) and [troubleshoot](SUPPORT.md).

The helpers use 127.0.0.1:18920. Keep the port private. The package guide uses 18791 as a separate example. Always use the actual port of your running instance.

## License and support

The binaries are proprietary. Read the license, activation privacy notice and third-party notices under `microstack/` before running them. Keep credentials and memory data private. See [Security](SECURITY.md), [Contributing](CONTRIBUTING.md) and [Changelog](CHANGELOG.md).

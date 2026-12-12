# BUBU Brain Microstack

**Run a local memory server from your terminal.** Keep an append-only record of the messages your application chooses to save. Search it by keyword across sessions, even when you change models. Native storage and lexical recall require no LLM or embeddings.

Each ZIP pairs the Rust server (`umem-core` **2.5.49**) with its command-line client (`bubu-ctl` **0.3.0**). Unpack both together. No compiler or desktop app is required.

[Quickstart](QUICKSTART.md) · [SHA-256 checksums](SHA256SUMS.txt) · [Releases](https://github.com/bubu-brain-com/bubu-brain/releases) · [Full app and vendor downloads](https://bubu-brain.com/#downloads)

## Choose your build

| Platform | Native package | Size |
| --- | --- | ---: |
| Android ARM64 · Termux | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-android-aarch64.zip) | 3.83 MB |
| Linux x64 · GNU | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-linux-x86_64.zip) | 4.21 MB |
| Linux x64 · static musl | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-linux-x86_64-musl-static.zip) | 4.21 MB |
| Windows x64 | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-windows-x86_64.zip) | 4.76 MB |
| macOS · Apple Silicon | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-macos-arm64.zip) | 3.61 MB |
| macOS · Intel | [Download ZIP](https://github.com/bubu-brain-com/bubu-brain/releases/download/v2.5.49-ctl.0.3.0/BUBU-CTL-0.3.0-kernel-2.5.49-macos-x86_64.zip) | 4.43 MB |

On Linux, choose GNU for glibc distributions or static musl for Alpine. On a Mac, check **About This Mac** for the chip. Android requires a terminal environment. The ZIP contains command-line executables, not an APK.

GitHub's automatic source archives contain the repository files only. For a graphical admin interface, app gateway or HTTPS proxy, use the separate full application.

## Try the CLI

After [checking the ZIP](QUICKSTART.md) and extracting it, run this from the package directory on Linux, macOS or Android.

```sh
chmod +x bubu-ctl umem-core
./bubu-ctl --version
./bubu-ctl --help
```

On Windows use ` .\bubu-ctl.exe --help ` in PowerShell. Continue with [a fresh local instance](QUICKSTART.md) to connect the client and check server status.

## License and support

This is a binary distribution. The server and CLI are proprietary. Read the [software license](https://bubu-brain.com/static/bubu-selfhost-license-2026-12-01.txt), package activation privacy notice and third-party notices before use. License limits apply. No activation key is included.

For reproducible installation problems, open an issue with your platform, package filename, expected result and redacted error. [Report security issues privately](SECURITY.md).

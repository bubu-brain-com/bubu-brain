# Changelog

## [BUBU Brain 1.6.15](docs/releases/1.6.15/release-1.6.15.md) — 2026-12-19

- Updated the app to 1.6.15 and the kernel to 2.5.54. The Android APK uses build 141.
- Added versioned downloads and SHA-256 checksums for six app packages and six standalone controller archives. The controller build is 0.4.0-dev.4 (prerelease).

## v2.5.53-ctl.0.3.0-activate.0.3.3

**Smaller checkpoint state.** Kernel 2.5.53 keeps the duplicate-detection index aligned with the most recent 100 checkpoints. Previously, fingerprints from older automatic checkpoints could accumulate indefinitely. On startup the kernel rebuilds the index from retained checkpoints and saves the corrected state automatically. Affected installations can see a smaller state file and faster startup. No manual edits to state.json are needed. This limit applies to checkpoint fingerprints, not to the number of stored messages.

**Online activation from the terminal.** The ZIP includes bubu-activate 0.3.3 alongside CTL 0.3.0. The helper requests a signed grant and submits it to the running kernel. It keeps a stable device ID in the data directory, reports structured license-server errors when available and saves the grant after kernel confirmation in the normal activation flow. Use --release to return a seat after local deactivation when retiring a device.

**New package layout.** Run bubu-activate from the extracted root. The controller and kernel are now in the microstack subdirectory. Existing scripts that call them from the root need updated paths. All six archives have new checksums.

**Upgrading.** Stop the old server, back up your installation and retain the complete data directory and ctl.env. Never start two kernels on the same data. The helper examples use port 18920. Keep your configured port on upgrades.

[Setup](QUICKSTART.md) · [License commands](CLI.md#activation) · [Verification](VERIFICATION.md)

## [v2.5.49-ctl.0.3.0-docs-r1](https://github.com/bubu-brain-com/bubu-brain/releases/tag/v2.5.49-ctl.0.3.0-docs-r1)

- Corrected release identifiers in two legal notices for Windows, Linux GNU, Linux musl and Android. Rebuilt and signed their manifests with timestamps. Terms and native binaries are unchanged. Both macOS ZIPs are byte-identical to the previous release.

- Added copyable PowerShell and Bash setup, startup and diagnostics.
- Added CPU and archive layout checks, a single-archive mode and regression tests.
- Documented package signature scope, verification steps and test coverage.

## [v2.5.49-ctl.0.3.0](https://github.com/bubu-brain-com/bubu-brain/releases/tag/v2.5.49-ctl.0.3.0)

First GitHub distribution of six existing native packages. Kernel 2.5.49 and CTL 0.3.0 are paired in each ZIP. No binary changes were made for GitHub.

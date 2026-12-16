# Changelog

## v2.5.53-ctl.0.3.0-activate.0.3.3

- Kernel 2.5.53 and CTL 0.3.0 now live in `microstack/`. The archive root contains the online activation client 0.3.3.
- Keep the data directory when upgrading. The helper reuses its installation identity and supports explicit seat release. See [Activation](CLI.md#activation).
- Updated all six ZIP hashes, download helpers and verification rules.

## [v2.5.49-ctl.0.3.0-docs-r1](https://github.com/bubu-brain-com/bubu-brain/releases/tag/v2.5.49-ctl.0.3.0-docs-r1)

- Corrected release identifiers in two legal notices for Windows, Linux GNU, Linux musl and Android. Rebuilt and signed their manifests with timestamps. Terms and native binaries are unchanged. Both macOS ZIPs are byte-identical to the previous release.

- Added copyable PowerShell and Bash setup, startup and diagnostics.
- Added CPU and archive layout checks, a single-archive mode and regression tests.
- Documented package signature scope, verification steps and test coverage.

## [v2.5.49-ctl.0.3.0](https://github.com/bubu-brain-com/bubu-brain/releases/tag/v2.5.49-ctl.0.3.0)

First GitHub distribution of six existing native packages. Kernel 2.5.49 and CTL 0.3.0 are paired in each ZIP. No binary changes were made for GitHub.

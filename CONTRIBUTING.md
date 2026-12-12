# Contributing

This repository publishes binary packages, documentation and verification tooling. Kernel and controller sources are outside this repository.

## Report a problem

For an installation or documentation issue, include the OS version, CPU, shell, release tag, exact filename, failing step, expected result and a minimal redacted error. Use synthetic data. Report suspected security or integrity problems [privately](SECURITY.md).

## Propose a change

Keep pull requests scoped to one issue. Explain the user-visible change and list what you tested. Use standard-library Python 3.10+ for verification, explicit error exits and offline tests. Run `python -m unittest -v` from the repository root. Test changed shell examples on the relevant native platform and document gaps. Never commit generated data, credentials, private logs, installers or ZIPs.

## Release review

Use a fresh tag for changed bytes. Compare every package to its production digest, inspect signatures, check legal version references and run [native acceptance](VERIFICATION.md). Review the README links against the actual asset names. Keep the release in draft until discrepancies are resolved or explicitly accepted by the maintainer.

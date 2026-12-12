# Release verification

Scope: **v2.5.49-ctl.0.3.0**, reviewed 12 December 2026. The release tag pins the original distribution. Use the current main branch for the expanded documentation and verifier.

| Target | ZIP / payloads | Both executable headers | Signature review | Runtime in this review |
| --- | --- | --- | --- | --- |
| Windows x64 | Pass / 9 | PE x64 | CMS checked | Start, doctor, info, restart |
| Linux GNU x64 | Pass / 9 | ELF x64 | CMS checked | Pending |
| Linux static musl x64 | Pass / 9 | ELF x64 | CMS checked | Pending |
| Android ARM64 | Pass / 9 | ELF AArch64 | CMS checked | Pending |
| macOS Apple Silicon | Pass / 8 | Mach-O ARM64 | Pending on macOS | Pending |
| macOS Intel | Pass / 8 | Mach-O x64 | Pending on macOS | Pending |

All six GitHub asset digests matched the production ZIPs. The Windows test used a local copy of the ZIP in place of the network download, a fresh configuration, loopback and PowerShell 7. Both status commands returned JSON on first start and restart. This review did not test a memory write, recall, license activation, graceful shutdown or backup restoration. CPU headers alone do not prove ABI compatibility.

## Reproduce the archive checks

From a checkout of main with Python 3.10+ and GitHub CLI, use a fresh destination.

```sh
gh release download v2.5.49-ctl.0.3.0 -R bubu-brain-com/bubu-brain -p 'BUBU-CTL-*.zip' -D packages
python3 verify.py packages
```

On Windows use `py -3 verify.py packages`. A single ZIP path also works. Expect one OK line per package and exit code 0. Any mismatch stops the check. The verifier uses the repository pins, checks CRC, manifest identity, member names, byte counts, SHA-256 and executable headers. It never extracts or launches a binary. The extra macOS legal manifest is covered by the ZIP digest.

## Publisher signatures

The Python tool does not verify signatures. Independently validate the publisher before relying on a download. See the included README.txt.

- Windows, Linux and Android use an embedded CMS manifest. Signature math, embedded bytes and the documented certificate fingerprint matched. The fingerprint is `d9ee582f298cdf5a8e332109e4dcb749efe59bc3d4e99b56a38d64d2f63b4876`. Certificate chain, timestamp trust and revocation were not independently validated. The Windows EXEs have no individual Authenticode signatures.
- Both Mac packages use a detached Apple signature. On the matching Mac, run the commands below from the extracted directory and confirm the expected developer identity, Swarmworx GmbH (7UDDFARHMY).

```sh
codesign --verify --strict --detached manifest.json.codesign manifest.json
codesign --verify --strict bubu-ctl
codesign --verify --strict umem-core
codesign -dv --verbose=4 umem-core
```

## Known packaging discrepancy

The Windows, Linux and Android copies of SOFTWARE-LICENSE.txt and ACTIVATION-PRIVACY.txt reference kernel 2.5.47. The package manifests identify 2.5.49. The original signed archives are unchanged. Resolve this discrepancy with the publisher before broad distribution. Corrected packages need a new release and fresh checksums.

## Native acceptance checklist

For each platform record OS version, CPU, shell, package digest, signature result and command exit codes. Use a disposable profile. Run the README from download through status, stop with Ctrl+C, restart, and repeat both checks. Use an authorized integration and synthetic data to test write, restart and recall separately. Never include a real token, customer record or activation key in test evidence.

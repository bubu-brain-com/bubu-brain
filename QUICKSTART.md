# Operating a local Microstack

Start with the [copyable commands](README.md#quick-start). If you downloaded a ZIP manually, compare its full SHA-256 with [the pinned list](SHA256SUMS.txt), then extract the entire package directly into a new private `bubu-microstack` directory under your home folder. On Unix run `chmod 700 bubu-ctl umem-core` there. Continue with step 2 for your shell.

[CLI commands and restart test](CLI.md) · [REST contract](REST_API.md) · [Archive checks](VERIFICATION.md)

## What runs where

| Component | Responsibility |
| --- | --- |
| umem-core | Foreground memory server bound to 127.0.0.1 in the example. Owns the data directory and enforces license limits. |
| bubu-ctl | Management client. Reads the port and token from the path in BUBU_CTL_CONFIG. It exits after each command. |
| Your integration | Chooses what to store and when to search. CTL 0.3.0 provides no message ingestion or search commands. |

Use the same profile for both terminals. The README sets BUBU_CTL_CONFIG explicitly so that setup leaves any default profile alone. The server receives the corresponding token through UMEM_INTERNAL_TOKEN. Do not source the config as shell code or paste it into an issue.

## Connect a REST client

From the repository root, run `python rest_client.py health` in terminal 2 with Python 3.10 or later. This checks connectivity. To test a write in a disposable profile, follow the [REST walkthrough](REST_API.md#first-request). See [authentication](REST_API.md#connection-and-authentication), [session writes](REST_API.md#write-a-session), [bounded recall](REST_API.md#bite-to-rebite) and [HTTP error handling](REST_API.md#failure-handling).

## Diagnose a failed start

| Symptom | First check |
| --- | --- |
| GitHub returns 404 | Check access with `gh auth status` and confirm the exact release tag. Private repositories require account access. |
| Digest mismatch | Stop. Confirm the filename and tag. Download again into a fresh location. Report repeated failures privately. |
| Cannot execute | Check CPU and OS, Unix permissions and the package signature. On Android use Termux home instead of shared storage. |
| Address in use | Check whether terminal 1 is already running. For a new instance choose a separate folder and change both 18920 values before initialization. |
| Connection refused | Check terminal 1 and the configured port. Confirm both terminals refer to the same folder. |
| Unauthorized | Restore the matching ctl.env. Never regenerate credentials in a live data directory. |
| Unexpected tier | Run info locally. Contact support privately about entitlements. Avoid posting raw JSON. |

## Restart, upgrade and rollback

1. Stop the foreground server with Ctrl+C. Wait until it exits.
2. Back up the entire installation privately, including data, configuration and the original ZIP. Keep credentials out of Git and cloud sync.
3. Verify the replacement archive in a separate directory. Check its release notes for migration requirements. Test with an isolated copy before changing the working installation.
4. For rollback, stop the new process and restore the old executables and their matching pre-upgrade data together. Do not assume older kernels can read newer on-disk formats.

Keep this setup on loopback. A remote deployment needs a separate network and authentication design.

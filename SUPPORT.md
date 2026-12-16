# Getting help

| Question | Where to start |
| --- | --- |
| Which ZIP do I need? | [Platform downloads](README.md#downloads) |
| The server or CLI will not start | [Configuration and recovery](QUICKSTART.md) |
| How can I verify a download? | [Checksums and publisher signatures](VERIFICATION.md) |
| I found a reproducible installation or documentation bug | [Open an issue](https://github.com/bubu-brain-com/bubu-brain/issues/new?template=package-report.md) with redacted steps |
| I suspect a vulnerability or a modified download | Stop using the affected file and follow [private reporting instructions](SECURITY.md) |
| I need help with activation or licensing | Email support@swarmworx.com privately. Include the platform and release version. |

Keep credentials, activation keys, personal records and full diagnostic output out of public reports.

## Activation troubleshooting

| Symptom | Action |
|---|---|
| GRANT_REQUIRED | Use the [online activation helper](CLI.md#activation) to obtain the signed grant. |
| License server returned 403 | Record the short error code. Check the subscription state and installation assignment before retrying. A 403 alone does not identify a seat limit. |
| SEAT_LIMIT_EXCEEDED | Release the seat on the retired installation using its original data directory. Contact support if it is unavailable. |
| Local 401 | Make sure both terminals use the same ctl.env and port. Check that the kernel received the matching internal token. |
| INVALID_PROOF | Check the installation directory and token pairing. Preserve the existing profile. |
| Timeout after submitting a key | Check the local license and server allocation before repeating the request. |

Never attach a grant, installation token, full configuration or raw activation response to an issue.

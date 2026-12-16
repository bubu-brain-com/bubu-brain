# Verify a Microstack archive

Use the [six SHA-256 values](SHA256SUMS.txt) for kernel 2.5.53, CTL 0.3.0 and bubu-activate 0.3.3. The [public manifest](https://download.bubu-brain.com/latest/manifest.json) lists desktop and mobile applications separately under platforms. Use the controllers section for Microstack downloads. Compare the full filename and hash before extraction.

## One ZIP

From the matching repository checkout, with Python 3.10 or later, pass the path of the original ZIP. Replace the filename for your platform.

~~~powershell
py -3 verify.py "$HOME/Downloads/BUBU-CTL-0.3.0-kernel-2.5.53-windows-x86_64.zip"
~~~

~~~bash
python3 verify.py "$HOME/Downloads/BUBU-CTL-0.3.0-kernel-2.5.53-linux-x86_64.zip"
~~~

For a manual comparison use Get-FileHash with -Algorithm SHA256 on Windows, sha256sum on Linux or shasum -a 256 on macOS. A mismatch means stop and obtain a fresh copy from the [download table](README.md#downloads).

## All six ZIPs

Place all six original ZIPs directly in a directory called packages. Run the following from the repository root with Python 3.10 or later. On Windows substitute py -3 for python3.

~~~bash
python3 verify.py packages
python3 -m unittest discover -v
~~~

The verifier checks the archive digest, ZIP integrity, target and versions, manifest inventory, payload sizes and hashes, and the CPU headers of the three executables. It checks for the outer CMS signature and the inner platform signature file. It does not establish certificate trust, Apple notarization or operating-system acceptance. Obtain the checksum list from a trusted checkout. If you have an older package, use the verification files from its original release tag.

## Runtime acceptance

Start the server and run [status](QUICKSTART.md#start-and-check). Test [license activation](CLI.md#activation) with an authorized key. Repeat status after a restart. Confirm a synthetic message can be retrieved using the [REST API](REST_API.md). Archive verification alone cannot establish that these operations work on your device.

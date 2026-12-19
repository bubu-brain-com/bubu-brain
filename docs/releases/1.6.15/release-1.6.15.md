# BUBU Brain 1.6.15

This release updates BUBU Brain from 1.6.14 to 1.6.15 and the kernel from 2.5.53 to 2.5.54. The standalone controller moves from 0.3.0 to 0.4.0-dev.4.

Choose the app to run BUBU Brain on your device. Choose the standalone controller if you need the command-line tools. The controller is a prerelease build (0.4.0-dev.4).

| Platform | App | Controller |
| --- | --- | --- |
| Windows x64 | [EXE](https://download.bubu-brain.com/releases/windows-x86_64/BUBU-Brain-1.6.15-kernel-2.5.54-windows-x86_64-Setup.exe) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/windows-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-windows-x86_64.zip) |
| Mac · Apple silicon | [PKG](https://download.bubu-brain.com/releases/macos-arm64/BUBU-Brain-1.6.15-macos-arm64-Installer.pkg) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-arm64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-macos-arm64.zip) |
| Mac · Intel | [PKG](https://download.bubu-brain.com/releases/macos-x86_64/BUBU-Brain-1.6.15-macos-x64-Installer.pkg) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/macos-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-macos-x86_64.zip) |
| Linux x86-64 · glibc | [TAR.GZ](https://download.bubu-brain.com/releases/linux-x86_64/BUBU-Brain-1.6.15-kernel-2.5.54-linux-x86_64.tar.gz) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-linux-x86_64.zip) |
| Linux x86-64 · musl | [TAR.GZ](https://download.bubu-brain.com/releases/linux-x86_64-musl-static/BUBU-Brain-1.6.15-kernel-2.5.54-linux-x86_64-musl-static.tar.gz) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/linux-x86_64-musl-static/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-linux-x86_64-musl-static.zip) |
| Android ARM64 | [APK](https://download.bubu-brain.com/releases/android-aarch64/BUBU-Brain-1.6.15-android.141-arm64.apk) | [ZIP](https://download.bubu-brain.com/releases/bubu_ctl/android-aarch64/BUBU-CTL-0.4.0-dev.4-kernel-2.5.54-android-aarch64.zip) |

On a Mac, check About This Mac for the chip or processor. On Linux, run `uname -m` and `ldd --version` to check your architecture and C library. Both Linux downloads require x86-64. Choose musl for Alpine Linux. The Android app is an ARM64 APK (build 141).

## Verify a download

Find the exact filename in [SHA256SUMS.txt](SHA256SUMS.txt). Compare all 64 hexadecimal digits with the result of the command for your system. If the values differ, stop before installing.

- Windows PowerShell — `Get-FileHash -Algorithm SHA256 -LiteralPath 'FILE'`
- macOS — `shasum -a 256 'FILE'`
- Linux — `sha256sum 'FILE'`

Replace FILE with the path to the downloaded file. For Android, you can verify the APK on your computer before transferring it.

The [live manifest](https://download.bubu-brain.com/latest/manifest.json) currently reports controller version 0.4.0. The archive filenames include the full prerelease suffix. Use the exact filenames and checksums for this release.

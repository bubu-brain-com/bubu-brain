"""Verify the pinned BUBU Brain Microstack release without extracting or running it."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
PREFIX = "BUBU-CTL-0.3.0-kernel-2.5.53-"
TARGETS = {
    "windows-x86_64": "win32-x64",
    "linux-x86_64": "linux-x64",
    "linux-x86_64-musl-static": "linux-x64-musl",
    "android-aarch64": "android-arm64",
    "macos-arm64": "darwin-arm64",
    "macos-x86_64": "darwin-x64",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_pins(path):
    pins = {}
    for line in path.read_text(encoding="ascii").splitlines():
        value, name = line.split()
        if name in pins or not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError(f"Duplicate or malformed pin: {name}")
        pins[name] = value
    if set(pins) != {PREFIX + key + ".zip" for key in TARGETS}:
        raise ValueError("Expected exactly the six published filenames")
    return pins


def matches_cpu(data, target):
    if target == "win32-x64":
        offset = int.from_bytes(data[60:64], "little")
        return data.startswith(b"MZ") and data[offset:offset+6] == b"PE\0\0\x64\x86"
    if target.startswith("darwin"):
        cpu = 12 if target.endswith("arm64") else 7
        return data[:8] == bytes.fromhex("cffaedfe") + bytes([cpu, 0, 0, 1])
    machine = 183 if target == "android-arm64" else 62
    return data[:6] == b"\x7fELF\x02\x01" and data[18:20] == bytes([machine, 0])


def verify(path, pins):
    if path.name not in pins or digest(path.read_bytes()) != pins[path.name]:
        raise ValueError(f"Unknown filename or SHA-256 mismatch: {path.name}")
    platform = path.name[len(PREFIX):-4]
    target = TARGETS[platform]
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or archive.testzip():
            raise ValueError("Duplicate member or bad ZIP checksum")
        manifest = json.loads(archive.read("manifest.json"))
        if (manifest["target"], manifest["version"], manifest["kernelVersion"]) != (
            platform, "0.3.0", "2.5.53"
        ):
            raise ValueError("Package identity mismatch")
        files = manifest["files"]
        listed = {item["path"] for item in files}
        if len(listed) != len(files):
            raise ValueError("Duplicate manifest path")
        extra = {"manifest.json", "manifest.json.p7"}
        if manifest.get("activationVersion") != "0.3.3":
            raise ValueError("Wrong activation version")
        suffix = ".exe" if target == "win32-x64" else ""
        for field, base in (("activationBinary", "bubu-activate"), ("kernelBinary", "microstack/umem-core"), ("nativeBinary", "microstack/bubu-ctl")):
            if manifest.get(field) != base + suffix:
                raise ValueError("Incorrect executable path")
        signature = "codesign" if target.startswith("darwin") else "p7"
        required = {"ACTIVATION.md", "README.txt", "microstack/manifest.json", "microstack/manifest.json." + signature}
        if not required <= listed or listed & extra or not archive.read("manifest.json.p7"):
            raise ValueError("Missing documentation or invalid manifest layout")
        if set(names) != listed | extra:
            raise ValueError("Unexpected archive layout")
        for item in files:
            data = archive.read(item["path"])
            if len(data) != item["bytes"] or digest(data) != item["sha256"]:
                raise ValueError(f"Payload mismatch: {item['path']}")
        for key in ("nativeBinary", "kernelBinary", "activationBinary"):
            name = manifest[key]
            if name not in listed or not matches_cpu(archive.read(name), target):
                raise ValueError(f"Unexpected binary architecture: {name}")
        print(f"OK  {target}  {len(files)} payloads  {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="One pinned ZIP or a directory with all six")
    args = parser.parse_args()
    pins = read_pins(ROOT / "SHA256SUMS.txt")
    if args.path.is_dir():
        for name in sorted(pins):
            verify(args.path / name, pins)
    else:
        verify(args.path, pins)


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as error:
        sys.exit(f"FAIL: {error}")

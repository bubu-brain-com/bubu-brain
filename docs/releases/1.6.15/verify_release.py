"""Verify the published 1.6.15 packages against the versioned download list."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import zipfile

HERE = Path(__file__).resolve().parent
TARGETS = {"windows-x86_64", "macos-arm64", "macos-x86_64", "linux-x86_64",
           "linux-x86_64-musl-static", "android-aarch64"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def matrix():
    data = json.loads((HERE / "release-1.6.15.json").read_text(encoding="utf-8"))
    rows = data["packages"]
    expected = {(target, kind) for target in TARGETS for kind in ("controller", "app")}
    require(len(rows) == len(expected) and
            {(r["platform"], r["kind"]) for r in rows} == expected, "platform matrix")
    checksums = (HERE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    require(len(checksums) == len(rows), "checksum count")
    for row in rows:
        filename = row["file"]
        require(filename == Path(filename).name and "/" not in filename and
                "\\" not in filename and ":" not in filename, "invalid filename")
        prefix = "bubu_ctl/" if row["kind"] == "controller" else ""
        url = f'https://download.bubu-brain.com/releases/{prefix}{row["platform"]}/{filename}'
        require(row["url"] == url, "download URL")
        require(row["sha256"] + "  " + filename in checksums, "checksum index")
    return rows


def inspect_zip(stream):
    with zipfile.ZipFile(stream) as archive:
        seen = set()
        for item in archive.infolist():
            name = item.orig_filename
            key = name.rstrip("/").casefold()
            require(name == item.filename and key and key not in seen and
                    "\\" not in name and ":" not in name and
                    all(p not in ("", ".", "..") for p in key.split("/")), "unsafe ZIP name")
            seen.add(key)
            mode = stat.S_IFMT(item.external_attr >> 16)
            require(mode in (0, stat.S_IFREG, stat.S_IFDIR), "special ZIP entry")
        require(seen and archive.testzip() is None, "ZIP CRC")


def verify(path, row):
    require(path.name == row["file"] and not path.is_symlink(), "wrong package")
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        require(stream.tell() == row["bytes"], "wrong size")
        require(digest.hexdigest() == row["sha256"], "wrong SHA-256")
        if row["kind"] == "controller":
            stream.seek(0)
            inspect_zip(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Download directory or release tree")
    parser.add_argument("--platform", choices=sorted(TARGETS))
    parser.add_argument("--kind", choices=("app", "controller"))
    args = parser.parse_args()
    for row in matrix():
        if args.platform and row["platform"] != args.platform:
            continue
        if args.kind and row["kind"] != args.kind:
            continue
        file = args.directory / row["file"]
        if not file.exists():
            file = args.directory / row["url"].split("/releases/", 1)[1]
        verify(file, row)
        print("OK", row["sha256"], row["file"])


if __name__ == "__main__":
    main()

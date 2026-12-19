import io
import re
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from verify_release import inspect_zip, matrix, verify


class ReleaseTests(unittest.TestCase):
    def test_inventory(self):
        rows = matrix()
        self.assertEqual(len({r["sha256"] for r in rows}), 12)
        self.assertEqual(len({r["url"] for r in rows}), 12)
        for r in rows:
            if r["kind"] == "controller":
                self.assertIn("0.4.0-dev.4-kernel-2.5.54", r["file"])

    def test_download_tables(self):
        here = Path(__file__).resolve().parent
        readme = (here.parents[2] / "README.md").read_text(encoding="utf-8")
        current = readme.split("## Downloads", 1)[1].split("## Previous Microstack release", 1)[0]
        guide = (here / "release-1.6.15.md").read_text(encoding="utf-8")
        expected = [row["url"] for row in matrix()]
        for document in (current, guide):
            table = "\n".join(line for line in document.splitlines() if line.startswith("|"))
            urls = re.findall(r"\]\(([^)]+)\)", table)
            self.assertCountEqual(urls, expected)

    def test_path_and_link_rejection(self):
        for name in ("../escape", "/abs", "C:/file", "dir\\file", "FILE", "link"):
            with self.subTest(name=name):
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as archive:
                    archive.writestr("file", b"x")
                    entry = zipfile.ZipInfo(name)
                    # ZipInfo normalizes backslashes on Windows. Test the raw archive name.
                    entry.filename = name
                    if name == "link":
                        entry.external_attr = (stat.S_IFLNK | 0o777) << 16
                    archive.writestr(entry, b"y")
                with self.assertRaises(ValueError):
                    inspect_zip(buf)

    def test_modified_bytes_and_platform(self):
        row = dict(matrix()[0], bytes=3)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / row["file"]
            file.write_bytes(b"abc")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify(file, row)
            with self.assertRaisesRegex(ValueError, "wrong package"):
                verify(file, matrix()[2])
            with self.assertRaisesRegex(ValueError, "wrong size"):
                verify(file, dict(row, bytes=4))


if __name__ == "__main__":
    unittest.main()

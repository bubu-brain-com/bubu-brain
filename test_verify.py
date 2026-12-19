"""Offline checks for documentation drift and invalid release inputs."""

import re
import tempfile
import unittest
from pathlib import Path

import verify


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.pins = verify.read_pins(verify.ROOT / "SHA256SUMS.txt")
        self.readme = (verify.ROOT / "README.md").read_text(encoding="utf-8")

    def test_links_and_hashes(self):
        prefix = "https://download.bubu-brain.com/releases/bubu_ctl/"
        archived = self.readme.split("### Archived downloads", 1)[1].split("## Quick start", 1)[0]
        urls = re.findall(r"\[ZIP\]\(([^)]+)\)", archived)
        self.assertCountEqual(urls, [prefix + name[len(verify.PREFIX):-4] + "/" + name for name in self.pins])
        for value in self.pins.values():
            self.assertIn(value, archived)

    def test_local_links(self):
        for doc in verify.ROOT.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if not link.startswith(("https://", "#")):
                    self.assertTrue((doc.parent / link.split("#")[0]).is_file(), link)

    def test_modified_zip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / next(iter(self.pins))
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                verify.verify(path, self.pins)

    def test_duplicate_pin(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pins.txt"
            line = (verify.ROOT / "SHA256SUMS.txt").read_text().splitlines()[0]
            path.write_text(line + "\n" + line, encoding="ascii")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                verify.read_pins(path)

    def test_cpu_mismatch(self):
        arm = bytes.fromhex("cffaedfe0c000001")
        self.assertTrue(verify.matches_cpu(arm, "darwin-arm64"))
        self.assertFalse(verify.matches_cpu(arm, "darwin-x64"))

    def test_helpers_match_release(self):
        for name, value in self.pins.items():
            script = 'microstack.ps1' if 'windows' in name else 'microstack.sh'
            body = (verify.ROOT / script).read_text(encoding='utf-8')
            self.assertIn(value, body)
            self.assertIn('BUBU-CTL-0.3.0-kernel-2.5.53-', body)
            self.assertIn('microstack', body)
            self.assertIn('doctor --json', body)
            self.assertIn('info --json', body)

    def test_release_layout_and_instructions(self):
        cli = (verify.ROOT / 'CLI.md').read_text(encoding='utf-8')
        for word in ('--release', '--grant-only', '--base-dir', '--kernel', '--token', 'bubu-activate'):
            self.assertIn(word, cli)
        for script in ('microstack.ps1', 'microstack.sh'):
            body = (verify.ROOT / script).read_text(encoding='utf-8').replace(chr(92), '/')
            for path in ('microstack/bubu-ctl', 'microstack/umem-core'):
                self.assertIn(path, body)
            self.assertNotIn('docs-r1', body)
            self.assertIn('18920', body)

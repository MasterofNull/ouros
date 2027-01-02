#!/usr/bin/env python3
"""Exercise the Nix formatting gate with real Alejandra input."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "governance/tier0.d/check-nix-format.sh"


@unittest.skipUnless(shutil.which("alejandra"), "alejandra unavailable")
class NixFormatTest(unittest.TestCase):
    def check(self, path: str, content: str) -> int:
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / path
            fixture.parent.mkdir(parents=True, exist_ok=True)
            fixture.write_text(content, encoding="utf-8")
            return subprocess.run(
                ["bash", str(GATE), "--files", path], cwd=directory, check=False
            ).returncode

    def test_formatted(self):
        self.assertEqual(self.check("foo.nix", "{x = 1;}\n"), 0)

    def test_unformatted(self):
        self.assertNotEqual(self.check("foo.nix", "{x=1;}\n"), 0)

    def test_excluded(self):
        self.assertEqual(self.check("templates/foo.nix", "{x=1;}\n"), 0)


if __name__ == "__main__":
    unittest.main()

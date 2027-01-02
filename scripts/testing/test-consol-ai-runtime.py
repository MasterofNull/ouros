#!/usr/bin/env python3
"""Verify runtime CLI forwarding and installed link direction."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]


class RuntimeCommands(unittest.TestCase):
    def test_aliases(self):
        nix = (ROOT / "nix/modules/core/ouros-cli.nix").read_text()
        for name in ("autonomy", "flywheels", "race", "boot-reconcile"):
            with self.subTest(name=name):
                legacy = f"aq-{name}"
                canonical = f"ouros-{name}"
                self.assertIn(f'      ln -s {canonical} "$out/bin/{legacy}"', nix)
                self.assertIn(f'scripts/ai/{canonical}}} "$out/bin/{canonical}"', nix)
                outputs = [
                    subprocess.check_output([ROOT / "scripts/ai" / command, "--help"])
                    for command in (canonical, legacy)
                ]
                self.assertEqual(*outputs)


if __name__ == "__main__":
    unittest.main()

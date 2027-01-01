#!/usr/bin/env python3
"""Check compatibility and installed alias direction."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ModelCommands(unittest.TestCase):
    def test_aliases(self):
        nix = (ROOT / "nix/modules/core/ouros-cli.nix").read_text().splitlines()
        for name in ("model-bench", "model-adopt", "llama-warm", "pkg-upgrade"):
            with self.subTest(name=name):
                legacy = ROOT / "scripts/ai" / ("aq-" + name)
                canonical = legacy.with_name("ouros-" + name)
                self.assertEqual(legacy.read_text().splitlines()[1], "# aq-shim")
                self.assertIn(f'      ln -sf ouros-{name} "$out/bin/aq-{name}"', nix)
                self.assertTrue(any(f'"$out/bin/ouros-{name}"' in line and
                                    line.startswith("      install ") or
                                    line == f'      chmod 0755 "$out/bin/ouros-{name}"'
                                    for line in nix))
                outputs = [subprocess.check_output([sys.executable, path, "--help"])
                           for path in (legacy, canonical)]
                self.assertEqual(*outputs)
        self.assertIn('      ln -sf ouros-model-bench "$out/bin/ouros-bench"', nix)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Regression tests for the consolidated developer commands."""
from pathlib import Path
import os
import re
import unittest


ROOT = Path(__file__).resolve().parents[2]


class Consolidation(unittest.TestCase):
    def test_entry_points(self):
        nix = (ROOT / "nix/modules/core/ouros-cli.nix").read_text()
        links = re.findall(r'ln -sf (\S+) "\$out/bin/([^"]+)"', nix)
        self.assertEqual([src for src, dst in links if dst == "ouros-brief"],
                         ["ouros-owner-brief"])
        for name in ("research", "owner-brief", "worktree-gc", "dev-tracker"):
            canonical = "ouros-" + name
            alias = "aq-" + name
            script = ROOT / "scripts/ai" / canonical
            self.assertTrue(os.access(script, os.X_OK))
            self.assertIn("# aq-usage-hook", script.read_text())
            shim = script.with_name(alias).read_text()
            self.assertEqual(shim.splitlines()[1], "# aq-shim")
            self.assertIn("runpy.run_path", shim)
            self.assertIn(canonical, shim)
            self.assertNotIn("aq-usage-hook", shim)
            self.assertIn(f'      install -m 0755 ${{../../../scripts/ai/{canonical}}} "$out/bin/{canonical}"', nix)
            self.assertEqual([src for src, dst in links if dst == alias], [canonical])
            self.assertNotIn(canonical, [dst for _, dst in links])


if __name__ == "__main__":
    unittest.main()

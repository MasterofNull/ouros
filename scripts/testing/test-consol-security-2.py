#!/usr/bin/env python3
"""Verify security entry points without executing the drills."""
import os
import unittest
from pathlib import Path
from unittest.mock import patch


class SecurityEntrypoints(unittest.TestCase):
    def test_delegation(self):
        directory = Path(__file__).resolve().parents[1] / "security"
        cli = (directory.parents[1] / "nix/modules/core/ouros-cli.nix").read_text()
        for name in "bwrap-sandbox|foundation-c-audit|landlock-probe|redteam-drill".split("|"):
            with self.subTest(name=name):
                target = directory / ("ouros-" + name)
                shim = directory / ("aq-" + name)
                self.assertIn(
                    f'install -m 0755 ${{../../../scripts/security/{target.name}}} "$out/bin/{target.name}"',
                    cli,
                )
                self.assertIn(f'ln -sf {target.name} "$out/bin/{shim.name}"', cli)
                self.assertNotRegex(cli, rf'ln\s+[^\n]*{shim.name}\s+["\']?\$out/bin/{target.name}')
                for path in (target, shim):
                    self.assertTrue(path.is_file() and os.access(path, os.X_OK))
                    compile(path.read_bytes(), str(path), "exec")
                with patch("runpy.run_path") as delegate:
                    exec(compile(shim.read_bytes(), str(shim), "exec"),
                         {"__name__": "__main__", "__file__": str(shim)})
                    delegate.assert_called_once_with(str(target), run_name="__main__")


if __name__ == "__main__":
    unittest.main()

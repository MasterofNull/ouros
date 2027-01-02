#!/usr/bin/env python3
"""Check executable governance implementations and legacy delegation."""

import os
from runpy import run_path
import unittest
from pathlib import Path
from unittest.mock import patch

GOVERNANCE = Path(__file__).resolve().parents[1] / "governance"


class GovernanceTest(unittest.TestCase):
    def test_unique_ci_check_ids(self):
        manifest = GOVERNANCE.parents[1] / "config" / "ci-checks.json"
        loader = run_path(str(GOVERNANCE / "lib/ci_checks_loader.py"))
        checks = loader["load_merged_ci_checks"](manifest)["checks"]
        ids = [check["id"] for check in checks]
        self.assertEqual(len(ids), len(set(ids)))

    def test_installed_guard(self):
        module = GOVERNANCE.parents[1] / "nix/modules/core/ouros-cli.nix"
        source = module.read_text(encoding="utf-8")
        self.assertIn('install -m 0755 ${../../../scripts/governance/ouros-guard-fast} "$out/bin/ouros-guard-fast"', source)
        for alias in ("aq-guard-fast", "ouros-guard"):
            self.assertIn(f'ln -sf ouros-guard-fast "$out/bin/{alias}"', source)
        self.assertNotRegex(source, r'ln\s+-sf\s+["\']?aq-guard-fast["\']?\s+["\']?\$out/bin/ouros-guard-fast')

    def test_gate_checkout(self):
        legacy = GOVERNANCE / "aq-gate-checkout"
        launcher = GOVERNANCE / "ouros-gate-checkout"
        self.assertEqual(os.readlink(legacy), "../ai/aq-gate-checkout")
        self.assertTrue(os.access(legacy, os.X_OK))
        self.assertTrue(os.access(launcher, os.X_OK))
        with patch("runpy.run_path") as delegate:
            run_path(str(launcher), run_name="__main__")
        delegate.assert_called_once_with(str(legacy.resolve()), run_name="__main__")

    def test_launchers(self):
        for name in ("guard-fast", "package-freeze"):
            with self.subTest(name=name):
                canonical = GOVERNANCE / f"ouros-{name}"
                legacy = GOVERNANCE / f"aq-{name}"
                for script in (canonical, legacy):
                    self.assertTrue(script.is_file())
                    self.assertTrue(os.access(script, os.X_OK))
                    compile(script.read_bytes(), str(script), "exec")
                with patch("runpy.run_path") as delegate:
                    run_path(str(legacy), run_name="__main__")
                delegate.assert_called_once_with(str(canonical), run_name="__main__")


if __name__ == "__main__":
    unittest.main()

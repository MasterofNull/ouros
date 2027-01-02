#!/usr/bin/env python3
"""Check operator dispatch, legacy forwarding and the spider service."""
import sys
import os
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/governance/lib"))
from ci_checks_loader import load_merged_ci_checks
AI = ROOT / "scripts/ai"
CLI = ROOT / "scripts/system/ouros"


class CoreOps(unittest.TestCase):
    def test_commands(self):
        env = dict(os.environ, PATH=f"{AI}:{os.environ['PATH']}")
        names = subprocess.check_output([CLI, "--list"], text=True).splitlines()
        for name in ("alerts", "rsi", "health-spider"):
            with self.subTest(name=name):
                target = AI / f"ouros-{name}"
                legacy = AI / f"aq-{name}"
                for path in (target, legacy):
                    self.assertTrue(os.access(path, os.X_OK))
                self.assertIn(name, names)
                self.assertIn(target.name, legacy.read_text())
                expected = subprocess.check_output([target, "--help"])
                self.assertEqual(subprocess.check_output([legacy, "--help"]), expected)
                self.assertEqual(subprocess.check_output([CLI, name, "--help"], env=env), expected)

    def test_service(self):
        source = (ROOT / "nix/modules/services/mcp-servers.nix").read_text()
        self.assertIn("/scripts/ai/ouros-health-spider", source)
        self.assertNotIn("/scripts/ai/aq-health-spider", source)

    def test_registry(self):
        checks = load_merged_ci_checks(ROOT / "config/ci-checks.json")["checks"]
        ids = [check["id"] for check in checks]
        self.assertEqual(len(ids), len(set(ids)))
        group = next(check for check in checks if check["id"] == "tests-aq")
        self.assertIn("scripts/testing/test-consol-core-ops.py", group["tests"])


if __name__ == "__main__":
    unittest.main()

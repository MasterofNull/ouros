#!/usr/bin/env python3
"""Purpose: Verify lease enforcement probe contract."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class LeaseProbeTest(unittest.TestCase):
    def run_probe(self, repo):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/security/ouros-lease-enforce-probe"),
             "--repo", str(repo), "--json"], capture_output=True, text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def test_admission(self):
        status, report = self.run_probe(ROOT)
        self.assertEqual(status, 0, report)
        self.assertTrue(report["ok"])
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["enforcement_probes"], {
            "valid": True, "missing": True, "expired": True,
            "revoked_epoch": True, "out_of_scope": True,
        })

    def test_missing_wiring(self):
        with tempfile.TemporaryDirectory() as repo:
            status, report = self.run_probe(repo)
        self.assertEqual(status, 1)
        self.assertFalse(report["ok"])
        self.assertTrue(report["failures"])


if __name__ == "__main__":
    unittest.main()

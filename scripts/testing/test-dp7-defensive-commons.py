#!/usr/bin/env python3
"""Exercise DP7 catalog validation and offline export."""

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class Commons(unittest.TestCase):
    def test_catalog(self) -> None:
        subprocess.run(["scripts/ai/aq-factory", "validate-pack", "--repo", "."], check=True)
        entries = json.loads(Path("factory/packs/packs-catalog.json").read_text())["packs"]
        self.assertTrue(any(item["pack_id"] == "dp7-shared-defensive-commons" and item["status"] == "planned" for item in entries))

    def test_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rules = root / "rules"
            rules.mkdir()
            rule = rules / "test.yml"
            out = root / "manifest.json"
            command = ["scripts/security/ouros-defensive-commons-export", "--rules-dir", str(rules), "--out", str(out), "--license"]
            rule.write_text("rules: [disk-check, risk-free, task-id]\n")
            for license_id in ("MIT", "Apache-2.0"):
                subprocess.run([*command, license_id], check=True)
                manifest = json.loads(out.read_text())
                self.assertEqual(manifest["license"], license_id)
                self.assertEqual(manifest["sha256"][rule.name], hashlib.sha256(rule.read_bytes()).hexdigest())
            self.assertEqual(subprocess.run([*command, "GPL"], check=False).returncode, 1)
            for marker in ("/home/", "/Users/", "sk-", "ghp_", "AKIA", "github_pat_", "-----BEGIN PRIVATE KEY-----"):
                rule.write_text(marker + "example")
                result = subprocess.run([*command, "MIT", "--json"], check=False, capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr.strip())
                self.assertEqual(json.loads(result.stdout)["violations"], [result.stderr.strip()])


if __name__ == "__main__":
    unittest.main()

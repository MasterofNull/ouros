#!/usr/bin/env python3
"""Exercise DP4 catalog registration and offline dependency upgrades."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class UpgradeTests(unittest.TestCase):
    def test_catalog(self) -> None:
        entries = json.loads((ROOT / "factory/packs/packs-catalog.json").read_text())["packs"]
        matches = [entry for entry in entries if entry["pack_id"] == "dp4-zero-stale-upgrades"]
        self.assertEqual(len(matches), 1)
        entry = matches[0]
        self.assertEqual(entry["status"], "planned")
        self.assertEqual(entry["manifest"], "factory/packs/dp4-zero-stale-upgrades.json")
        manifest = json.loads((ROOT / entry["manifest"]).read_text())
        contract = json.loads((ROOT / "contracts/factory-domain-pack-v1.json").read_text())
        self.assertFalse(set(contract["required"]) - manifest.keys())
        if not contract["additionalProperties"]:
            self.assertFalse(manifest.keys() - contract["properties"].keys())
        self.assertEqual(manifest["pack_id"], entry["pack_id"])
        self.assertEqual(manifest["status"], "planned")
        self.assertEqual(manifest["prerequisites"], entry["prerequisites"])
        for path in [manifest["entry_manifest"], manifest["parity_test"], *manifest["layers"]]:
            target = (ROOT / path).resolve()
            self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), path)

    def test_bumps(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            notes = Path(directory) / "notes"
            command = [str(ROOT / "scripts/governance/ouros-upgrade-diff-check"), "--json",
                       "--release-notes", str(notes), "--v1-flags", '["--old"]',
                       "--v2-flags"]
            notes.write_text("The default value of --x is now off. --y is no longer supported.")
            result = subprocess.run([*command[:-3], "--v1-flags", '{"--x":"on"}',
                                     "--v2-flags", '{"--x":"off"}'], capture_output=True, check=False)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertTrue(report["breaking"])
            self.assertEqual(report["changed_defaults"], ["--x"])
            for verb in ("remove", "removes", "removed", "drop", "drops", "dropped"):
                notes.write_text(verb + " support")
                result = subprocess.run([*command, '["--old"]'], capture_output=True, check=False)
                self.assertEqual(result.returncode, 1)
            notice = "BREAKING: renamed --old to --new"
            notes.write_text(notice)
            result = subprocess.run([*command, '["--new"]'], capture_output=True, check=False)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertEqual(report["removed_flags"], ["--old"])
            self.assertEqual(report["release_note_breaks"], [notice])
            subprocess.run([*command, '["--new"]', "--allow-breaking"], check=True)
            notes.write_text("Minor performance improvements")
            subprocess.run([*command, '["--old", "--new"]'], check=True)


if __name__ == "__main__":
    unittest.main()

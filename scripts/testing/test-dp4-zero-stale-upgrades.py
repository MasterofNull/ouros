#!/usr/bin/env python3
"""Exercise DP4 catalog registration and offline dependency upgrades."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class UpgradeTests(unittest.TestCase):
    def test_catalog(self) -> None:
        subprocess.run(["scripts/ai/aq-factory", "validate-pack", "--repo", "."], check=True)
        catalog = json.loads(Path("factory/packs/packs-catalog.json").read_text())
        self.assertTrue(any(pack["pack_id"] == "dp4-zero-stale-upgrades"
                            and pack["status"] == "planned" for pack in catalog["packs"]))

    def test_bumps(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            notes = Path(directory) / "notes"
            command = ["scripts/governance/ouros-upgrade-diff-check", "--json",
                       "--release-notes", str(notes), "--v1-flags", '["--old"]',
                       "--v2-flags"]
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

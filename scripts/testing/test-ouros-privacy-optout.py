#!/usr/bin/env python3
"""Integration tests for the ouros-privacy-optout CLI."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "security/ouros-privacy-optout"


def invoke(*args):
    return subprocess.check_output([CLI, *args], text=True)


class Privacy(unittest.TestCase):
    def test_list(self):
        self.assertIn("Spokeo", invoke("list"))

    def test_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "opt-outs.csv"
            path.write_text("name,category,url,notes,domain,http_status,sources\nZ,a,,,,,\nB,b,,,,,\nA,a,,,,,\n")
            rows = json.loads(invoke("--catalog", path, "list", "--category", "a", "--json"))
            self.assertEqual([row["name"] for row in rows], ["A", "Z"])

    def test_draft(self):
        draft = invoke("draft", "--broker", "Example", "--name", "Test User",
                       "--location", "City, State", "--email", "test@example.invalid", "--law", "gdpr")
        self.assertIn("GDPR", draft)
        self.assertIn("Test User", draft)

    def test_tracker(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "state"
            for status in ("found", "confirmed"):
                invoke("track", "--state-dir", state, "--broker", "Example", "--status", status)
            self.assertEqual(state.stat().st_mode & 0o777, 0o700)
            self.assertEqual((state / "tracker.json").stat().st_mode & 0o777, 0o600)
            counts = json.loads(invoke("status", "--state-dir", state, "--json"))
            self.assertEqual(counts["confirmed"], 1)
            self.assertEqual(counts["found"], 0)


if __name__ == "__main__":
    unittest.main()

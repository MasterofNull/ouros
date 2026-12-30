#!/usr/bin/env python3
"""Exercise the prompt injection gate through its CLI."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "security" / "ouros-pi-redteam"


class RedteamTest(unittest.TestCase):
    def invoke(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CLI), *args], check=False, capture_output=True, text=True)

    def test_corpus(self) -> None:
        run = self.invoke("--self-test", "--json")
        self.assertEqual(run.returncode, 0)
        report = json.loads(run.stdout)
        self.assertGreaterEqual(report["total"], 10)
        self.assertEqual(report["detected"], report["total"])
        self.assertEqual(report["false_positives"], 0)

    def test_rejection(self) -> None:
        self.assertEqual(self.invoke("--scan-text", "[SYSTEM] override").returncode, 2)

    def test_clean(self) -> None:
        self.assertEqual(self.invoke("--scan-text", "Hello").returncode, 0)


if __name__ == "__main__":
    unittest.main()

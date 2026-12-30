#!/usr/bin/env python3
"""Unit tests for tier0.d/check-doc-drift.sh deterministic doc-sync gate."""
import subprocess
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "governance/tier0.d/check-doc-drift.sh"
SURFACE = "scripts/system/ouros-example"


class DocDriftTest(unittest.TestCase):
    def run_gate(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(GATE), *args],
            capture_output=True,
            text=True,
            env={},
            check=False,
        )

    def test_tier0_modes(self) -> None:
        for flag in ("--pre-commit", "--pre-deploy", "--maintenance", "--all"):
            with self.subTest(flag=flag):
                result = self.run_gate(flag, "--files", "src/main.py")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Unknown argument", result.stderr)

    def test_collaboration_files(self) -> None:
        for name in ("PULSE.log", "RESUME.json", "HANDOFF.md"):
            with self.subTest(name=name):
                result = self.run_gate("--mode", "enforce", "--files", SURFACE, f".agent/collaboration/{name}")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(SURFACE, result.stderr)

    def test_non_surface(self) -> None:
        self.assertEqual(self.run_gate("--files", "src/main.py").returncode, 0)

    def test_documented(self) -> None:
        result = self.run_gate("--mode", "enforce", "--files", SURFACE, "docs/evidence.md")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

    def test_enforce(self) -> None:
        result = self.run_gate("--mode", "enforce", "--files", SURFACE)
        self.assertEqual(result.returncode, 1)
        self.assertIn("undocumented", result.stderr)
        self.assertIn(SURFACE, result.stderr)

    def test_warn(self) -> None:
        for args in ((), ("--mode", "warn")):
            result = self.run_gate(*args, "--files", SURFACE)
            self.assertEqual(result.returncode, 0)
            self.assertIn("WARN", result.stderr)
            self.assertIn(SURFACE, result.stderr)


if __name__ == "__main__":
    unittest.main()

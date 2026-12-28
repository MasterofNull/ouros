#!/usr/bin/env python3
"""Unit tests for ouros-workspace --help branding."""
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


class TestOurosCliCutover(unittest.TestCase):
    def test_workspace_help_uses_ouros_branding(self) -> None:
        proc = subprocess.run(
            ["bash", str(REPO / "scripts/ai/aq-workspace"), "--help"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Ouros", proc.stdout)
        self.assertIn("ouros-workspace", proc.stdout)
        self.assertNotIn("AQ-OS SOTA Agentic Workspace", proc.stdout)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Test worktree sterility and parity for ouros-grade-vm."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

GATES = Path(__file__).resolve().parents[1] / "governance/tier0.d"


class WorktreeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / ".git").write_text("gitdir: missing/worktree\n")

    def test_sterility(self):
        for flags, success in [([], True), (["--pre-commit"], False)]:
            result = subprocess.run(
                ["bash", GATES / "check-sterility-leak-guard.sh", *flags],
                cwd=self.root, env=dict(os.environ, STERILITY_GUARD_ROOT=str(self.root)),
                capture_output=True,
            )
            self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_parity(self):
        scanner = self.root / "gitleaks"
        scanner.write_text('#!/bin/sh\npwd > scanned\n')
        scanner.chmod(0o700)
        for explicit in (True, False):
            env = {"PATH": str(self.root)}
            if explicit:
                env["GITLEAKS_PARITY_ROOT"] = str(self.root)
            subprocess.run([shutil.which("bash"), GATES / "check-gitleaks-ci-parity.sh"],
                           env=env, cwd=GATES if explicit else self.root, check=True)
            self.assertEqual((self.root / "scanned").read_text().strip(), str(self.root))

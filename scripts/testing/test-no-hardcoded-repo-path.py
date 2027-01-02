#!/usr/bin/env python3
"""Unit tests for the Tier-0 check-no-hardcoded-repo-path.sh ratchet."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class RepoPathTest(unittest.TestCase):
    def test_precommit_and_ci_modes(self):
        gate = Path(__file__).resolve().parents[1] / "governance/tier0.d/check-no-hardcoded-repo-path.sh"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = dict(os.environ, REPO_ROOT=directory, TIER0_CI="0")

            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

            def check(*mode_args, ci=False):
                run_env = dict(env, TIER0_CI="1" if ci else "0")
                return subprocess.run(["bash", gate, *mode_args], env=run_env, capture_output=True).returncode

            git("init")
            target = root / "nix/example.nix"
            target.parent.mkdir()
            legacy = "Documents/" + "NixOS-Dev-Quick-Deploy\n"
            target.write_text(legacy)
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "baseline")

            # Clean staged edit passes; unstaged dirty legacy line does not block --pre-commit
            target.write_text(legacy + "safe\n")
            git("add", ".")
            target.write_text(legacy + "safe\n" + legacy)
            self.assertEqual(check("--pre-commit"), 0)

            # Staging a new hardcoded legacy line fails --pre-commit
            git("add", ".")
            self.assertEqual(check("--pre-commit"), 1)

            # Excluded test paths pass even when adding the legacy literal
            git("checkout", "HEAD", "--", "nix/example.nix")
            test_file = root / "scripts/testing/test-sample.py"
            test_file.parent.mkdir(parents=True)
            test_file.write_text(legacy)
            git("add", ".")
            self.assertEqual(check("--pre-commit"), 0)

            # Committed regression in scripts/ fails --ci mode
            script_file = root / "scripts/helper.sh"
            script_file.write_text(legacy)
            git("add", "scripts/helper.sh")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "regression")
            self.assertEqual(check("--ci", ci=True), 1)


if __name__ == "__main__":
    unittest.main()

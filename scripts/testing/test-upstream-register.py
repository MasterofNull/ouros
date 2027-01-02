#!/usr/bin/env python3
"""Exercise overlay coverage, ownership and patch attribution."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "scripts/governance/ouros-upstream-register"


class Register(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("config/upstream-register.json", "contracts/upstream-register-v1.json",
                     "scripts/governance/ouros-upstream-register"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / name).read_bytes())
        self.data = json.loads((self.root / "config/upstream-register.json").read_text())
        for name in self.data:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        (self.root / "config/harness-first-platform-owners.txt").write_text("@owner")
        self.file = self.root / "input"

    def run_cli(self, *args):
        return subprocess.run(["python3", self.root / CLI.relative_to(ROOT), *args],
                              capture_output=True, check=False)

    def test_real_repo_register(self):
        result = subprocess.run(
            [CLI, "validate", "--json"], cwd=ROOT,
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), {"valid": True, "error": None})

    def test_coverage(self):
        self.assertEqual(self.run_cli("validate", "--json").returncode, 0)
        (self.root / "nix/overlays/new.nix").touch()
        self.assertEqual(self.run_cli("validate", "--json").returncode, 1)

    def test_transitions(self):
        for status in ("proposed", "submitted", "merged", "retired", "invalid"):
            self.data[next(iter(self.data))] = status
            self.file.write_text(json.dumps(self.data))
            args = ("validate", "--candidate", self.file, "--actor")
            guest = self.run_cli(*args, "guest")
            self.assertEqual(guest.returncode, 1)
            if status != "invalid":
                self.assertIn(b"owner required", guest.stderr)
            self.assertEqual(self.run_cli(*args, "owner").returncode, int(status == "invalid"))

    def test_removed_overlay(self):
        register = self.root / "config/upstream-register.json"
        self.file.write_text(json.dumps(self.data))
        self.data["nix/overlays/removed.nix"] = "submitted"
        register.write_text(json.dumps(self.data))

        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

        git("init")
        git("add", "-f", str(register))
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "base")
        git("tag", "base")
        git("mv", str(register), "previous")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "remove")
        args = ("validate", "--candidate", self.file)
        self.assertEqual(self.run_cli(*args).returncode, 0)
        guest = self.run_cli(*args, "--base-ref", "base", "--actor", "guest")
        self.assertEqual(guest.returncode, 1)
        self.assertIn(b"owner required", guest.stderr)
        self.assertEqual(self.run_cli(*args, "--base-ref", "base", "--actor", "owner").returncode, 0)

    def test_patch(self):
        for text in ("Co-Authored-By: Claude", "Co-authored-by: AI", "Generated with",
                     "Signed-off-by: BuildBot", "Co-authored-by: noreply"):
            self.file.write_text(text)
            self.assertEqual(self.run_cli("check-patch", self.file).returncode, 1)
        self.file.write_text("Co-authored-by: Human <person@example.org>")
        self.assertEqual(self.run_cli("check-patch", self.file).returncode, 0)


if __name__ == "__main__":
    unittest.main()

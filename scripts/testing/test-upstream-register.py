#!/usr/bin/env python3
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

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
        self.file = self.root / "input"

    def run_cli(self, *args):
        return subprocess.run(["python3", self.root / CLI.relative_to(ROOT), *args],
                              capture_output=True).returncode

    def test_coverage(self):
        self.assertEqual(self.run_cli("validate", "--json"), 0)
        (self.root / "nix/overlays/new.nix").touch()
        self.assertEqual(self.run_cli("validate", "--json"), 1)

    def test_transitions(self):
        owners = self.root / "config/harness-first-platform-owners.txt"
        for status in ("proposed", "submitted", "merged", "retired", "invalid"):
            self.data[next(iter(self.data))] = status
            self.file.write_text(json.dumps(self.data))
            args = ("validate", "--candidate", self.file, "--actor")
            self.assertEqual(self.run_cli(*args, "guest"), 1)
            owners.write_text("@owner")
            self.assertEqual(self.run_cli(*args, "owner"), int(status == "invalid"))

    def test_patch(self):
        for text in ("Co-Authored-By: Claude", "Co-authored-by: AI", "Generated with",
                     "Signed-off-by: BuildBot", "Co-authored-by: noreply"):
            self.file.write_text(text)
            self.assertEqual(self.run_cli("check-patch", self.file), 1)
        self.file.write_text("Co-authored-by: Human <person@example.org>")
        self.assertEqual(self.run_cli("check-patch", self.file), 0)


if __name__ == "__main__":
    unittest.main()

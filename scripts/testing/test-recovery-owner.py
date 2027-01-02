#!/usr/bin/env python3
"""Purpose: Verify recovery owner contract."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "ai/ouros-recovery-owner"


class Recovery(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.record = dict(status="active", id="one", owner="coordinator", lease_expires_at="2099-01-01T00:00:00Z")
        for name in ("approvals", "PENDING", "checkpoints"):
            self.write(name)

    def write(self, name):
        (self.root / f"{name}.json").write_text(json.dumps([self.record]))

    def cli(self, code, command="inspect", *flags):
        result = subprocess.run([CLI, command, "--state-dir", self.root, "--json", *flags],
                                capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout)

    def test_valid(self):
        self.assertEqual(self.cli(0)["plan"], [])

    def test_legacy_pending(self):
        pending = self.root / "PENDING.json"
        wrapper = dict(in_flight=[self.record], updated_at="unchanged")
        pending.write_text(json.dumps(wrapper))
        self.cli(0)
        for field in ("lease_expires_at", "status"):
            with self.subTest(field=field):
                record = self.record.copy()
                record.pop(field)
                wrapper["in_flight"] = [record]
                pending.write_text(json.dumps(wrapper))
                self.cli(0, "reconcile")
                record["status"] = "held"
                self.assertEqual(json.loads(pending.read_text()), wrapper)
                self.cli(0)

    def test_wiring(self):
        repo = CLI.parents[2]
        dispatch = (repo / "scripts/system/ouros").read_text()
        package = (repo / "nix/modules/core/ouros-cli.nix").read_text()
        self.assertIn("recovery-owner)", dispatch)
        self.assertIn("exec ouros-recovery-owner", dispatch)
        self.assertIn("scripts/ai/ouros-recovery-owner", package)
        self.assertIn("$out/bin/ouros-recovery-owner", package)

    def test_projection(self):
        self.record["authority"] = "projection"
        self.write("approvals")
        self.assertIn("authority", self.cli(1, "reconcile", "--dry-run")["error"])

    def test_corrupt(self):
        (self.root / "checkpoints.json").write_text("{")
        self.assertIn("error", self.cli(1, "reconcile", "--dry-run"))

    def test_recovery(self):
        self.record["lease_expires_at"] = "2000-01-01T00:00:00Z"
        self.write("PENDING")
        self.record["lease_expires_at"] = None
        self.write("checkpoints")
        pending = self.root / "PENDING.json"
        pending.chmod(0o640)
        plan = self.cli(1)["plan"]
        self.assertEqual([item["reason"] for item in plan], ["expired", "orphaned"])
        self.assertEqual(self.cli(0, "reconcile", "--dry-run")["plan"], plan)
        self.assertFalse((self.root / "archive").exists())
        self.assertEqual(self.cli(0, "reconcile")["plan"], plan)
        self.assertEqual(pending.stat().st_mode & 0o7777, 0o640)
        self.assertEqual(len(list(self.root.glob("archive/*/*.json"))), 2)
        self.cli(0)


if __name__ == "__main__":
    unittest.main()

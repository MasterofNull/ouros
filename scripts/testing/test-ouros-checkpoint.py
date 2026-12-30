#!/usr/bin/env python3
"""Exercise checkpoint persistence through the CLI."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "ai/ouros-checkpoint"


class Checkpoint(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(CLI),
                *args,
                "--state-dir",
                str(self.root),
                "--allow-tmp",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def save(self, task: str) -> None:
        result = self.cli(
            "save",
            "--task-id",
            task,
            "--phase",
            "tested",
            "--payload",
            '{"x":1}',
            "--max-entries",
            "3",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_round_trip(self) -> None:
        self.save("a")
        result = self.cli("load", "--task-id", "a")
        self.assertEqual(result.returncode, 0)
        record = json.loads(result.stdout)
        self.assertEqual(record["payload"], {"x": 1})
        self.assertEqual(record["sha256"], hashlib.sha256(b'{"x":1}').hexdigest())

    def test_corruption(self) -> None:
        self.save("a")
        path = self.root / "a.json"
        path.write_text(path.read_text().replace('"x":1', '"x":2'))
        self.assertEqual(self.cli("load", "--task-id", "a").returncode, 2)

    def test_foreign_json_survives(self) -> None:
        config = self.root / "config.json"
        config.write_text('{"enabled":true}')
        os.utime(config, (1, 1))
        for task in "abcd":
            self.save(task)
        self.assertTrue(config.exists(), "config.json deleted")
        self.assertEqual(config.read_text(), '{"enabled":true}')
        result = self.cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        listing = json.loads(result.stdout)
        self.assertEqual(listing["count"], 3)
        self.assertEqual([r["task_id"] for r in listing["checkpoints"]], list("dcb"))

    def test_ring(self) -> None:
        for task in "abcde":
            self.save(task)
        self.assertEqual(
            sorted(p.name for p in self.root.iterdir()), ["c.json", "d.json", "e.json"]
        )
        listing = json.loads(self.cli("list").stdout)
        self.assertEqual(listing["count"], 3)
        self.assertEqual([r["task_id"] for r in listing["checkpoints"]], list("edc"))

    def test_tmp(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(CLI),
                "save",
                "--state-dir",
                "/tmp",  # noqa: S108
                "--task-id",
                "a",
                "--phase",
                "plan",
                "--payload",
                "{}",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--allow-tmp", result.stderr)


if __name__ == "__main__":
    unittest.main()

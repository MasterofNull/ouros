#!/usr/bin/env python3
"""Unit tests for scripts/system/ouros-proto-sync."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class SyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.remote = Path(temp.name) / "remote"
        self.local = Path(temp.name) / "local"
        self.git(self.remote.parent, "init", "-b", "main", str(self.remote))
        self.commit(self.remote, "base")
        self.git(self.remote.parent, "clone", str(self.remote), str(self.local))
        self.git(self.local, "switch", "-c", "proto/test")
        self.commit(self.remote, "upstream")

    def git(self, root, *args):
        return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                        *args], cwd=root, text=True, stderr=subprocess.PIPE)

    def commit(self, root, value, name="file"):
        (root / name).write_text(value)
        self.git(root, "add", name)
        self.git(root, "commit", "-m", value)

    def sync(self, code=0):
        tool = Path(__file__).resolve().parents[1] / "system/ouros-proto-sync"
        result = subprocess.run([tool, "--json"], cwd=self.local, capture_output=True, text=True,
                                env={**os.environ, "GIT_AUTHOR_NAME": "Test",
                                     "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
                                     "GIT_COMMITTER_EMAIL": "test@example.invalid"}, check=False)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_branch_guard(self):
        for branch in ("main", "--detach"):
            self.git(self.local, "switch", branch)
            self.assertIn("non-main", self.sync(1)["error"])

    def test_fast_forward(self):
        self.assertTrue(self.sync()["synced"])
        self.assertTrue(self.sync()["already_up_to_date"])

    def test_merge(self):
        self.commit(self.local, "local", "other")
        self.assertTrue(self.sync()["synced"])
        self.assertEqual((self.local / "file").read_text(), "upstream")

    def test_dirty(self):
        (self.local / "dirty").touch()
        self.assertFalse(self.sync(1)["synced"])

    def test_conflict(self):
        self.commit(self.local, "local")
        head = self.git(self.local, "rev-parse", "HEAD")
        self.assertEqual(self.sync(1)["conflicts"], ["file"])
        self.assertEqual(self.git(self.local, "status", "--porcelain"), "")
        self.assertEqual(self.git(self.local, "rev-parse", "HEAD"), head)


if __name__ == "__main__":
    unittest.main()

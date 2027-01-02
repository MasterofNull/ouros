#!/usr/bin/env python3
"""Exercise workspace discovery and sandbox boundaries."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "ai/ouros-workspace-dispatch"


class Dispatch(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for name in ("repo-b", "repo-a"):
            subprocess.run(["git", "init", "-q", str(self.root / name)], check=True)
        (self.root / "plain").mkdir()

    def invoke(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI), *args, "--projects-root", str(self.root), "--json"],
            capture_output=True,
            text=True,
            env={},
            check=False,
        )

    def test_discover(self) -> None:
        projects = json.loads(self.invoke("discover").stdout)
        self.assertEqual(
            [item["project_id"] for item in projects], ["repo-a", "repo-b"]
        )

    def test_plan(self) -> None:
        argv = json.loads(
            self.invoke("plan", "--project", "repo-a", "--task-id", "job").stdout
        )
        self.assertEqual(argv[argv.index("--dev") + 1], "/dev")
        self.assertEqual(argv.count("--bind"), 1)
        index = argv.index("--bind")
        self.assertEqual(
            argv[index + 1 : index + 3], [str(self.root / "repo-a"), "/workspace"]
        )
        self.assertNotIn("repo-b", str(argv))
        for key, value in {
            "OUROS_PROJECT_ID": "repo-a",
            "OUROS_LEASE_KEY": "repo-a:job",
            "OUROS_A2A_SUBJECT": "ouros.a2a.repo-a.codex.task",
        }.items():
            self.assertEqual(argv[argv.index(key) + 1], value)

    def test_dotted_project(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root / "my.site")], check=True)
        projects = json.loads(self.invoke("discover").stdout)
        self.assertIn("my.site", [item["project_id"] for item in projects])
        result = self.invoke("plan", "--project", "my.site", "--task-id", "job")
        self.assertEqual(result.returncode, 0)

    def test_worktree(self) -> None:
        repo = self.root / "repo-a"
        vendor = repo / "vendor"
        (repo / ".git/modules").mkdir()
        subprocess.run(
            ["git", "init", "-q", "--separate-git-dir=.git/modules/sub", "sub"],
            cwd=repo, check=True,
        )
        subprocess.run(["git", "init", "-q", str(vendor / "lib")], check=True)
        linked = repo / "linked"
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "-qm", "initial", "--allow-empty"], cwd=repo, check=True
        )
        subprocess.run(["git", "worktree", "add", "-q", "--detach", str(linked)],
                       cwd=repo, check=True)
        admin = repo / ".git/worktrees/linked"
        for label, extra in (("main", []), ("linked", ["--worktree", str(linked)])):
            with self.subTest(label=label):
                argv: list[str] = json.loads(
                    self.invoke("plan", "--project", "repo-a", "--task-id", "job", *extra).stdout
                )
                overlays = []
                if not extra:
                    for i, arg in enumerate(argv):
                        if arg == "--bind":
                            self.assertFalse(Path(argv[i + 2]).is_relative_to("/workspace/.git"))
                    self.assertIn(["--bind", str(vendor), "/workspace/vendor"],
                                  [argv[i:i+3] for i in range(len(argv))])
                    overlays.extend([
                        (linked, "/workspace/linked"),
                        (linked / ".git", "/workspace/linked/.git"),
                        (admin, "/workspace/.git/worktrees/linked"),
                    ])
                if extra:
                    overlays.extend((path, str(path)) for path in (repo / ".git", admin))
                overlays.append(((linked if extra else repo) / ".git", "/workspace/.git"))
                last_bind = max(i for i, arg in enumerate(argv) if arg == "--bind")
                for source, dest in overlays:
                    self.assertTrue(any(
                        argv[i:i+3] == ["--ro-bind", str(source), dest]
                        for i in range(last_bind + 3, len(argv))
                    ), dest)
                git_path = os.path.realpath(shutil.which("git") or "")
                bwrap_path = shutil.which("bwrap")
                if not bwrap_path or not git_path.startswith("/nix/store/"):
                    self.skipTest("live bwrap sandbox check requires bwrap and Nix-store git (dispatcher binds /nix/store only)")
                result = subprocess.run(
                    [*argv, git_path, "status"],
                    capture_output=True, text=True, check=False
                )
                print(f"{label} bwrap git status exit {result.returncode}", flush=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                probe = """
import errno, os, sys

def blocked(expected, operation, *args):
    try:
        operation(*args)
    except OSError as error:
        if error.errno != expected:
            raise
        print(error, flush=True)
    else:
        raise SystemExit(f"Unexpected success: {args}")

git = "/workspace/.git"
if sys.argv[1] == "main":
    blocked(errno.EROFS, os.open, git + "/config", os.O_WRONLY)
    blocked(errno.EROFS, os.open, git + "/hooks/pre-commit", os.O_WRONLY | os.O_CREAT)
    blocked(errno.EROFS, os.open, "/workspace/sub/.git", os.O_WRONLY)
    blocked(errno.EBUSY, os.rename, "/workspace/sub", "/workspace/sub.old")
    blocked(errno.EBUSY, os.rename, git, git + "old")
    vendor = "/workspace/vendor"
    blocked(errno.EBUSY, os.rename, vendor, vendor + ".old")
    blocked(errno.EROFS, os.open, vendor + "/lib/.git/HEAD", os.O_WRONLY)
    nested = "/workspace/linked"
    blocked(errno.EROFS, os.open, nested + "/.git", os.O_WRONLY)
    blocked(errno.EBUSY, os.rename, nested, nested + "old")
    blocked(errno.EROFS, os.open, git + "/worktrees/linked/HEAD", os.O_WRONLY)
    destination = git + "/commondir"
else:
    blocked(errno.EROFS, os.open, git, os.O_WRONLY)
    destination = sys.argv[2] + "/config.worktree"
blocked(errno.EROFS, os.open, destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
"""
                subprocess.run(
                    [*argv, os.path.realpath(sys.executable), "-c", probe, label, str(admin)],
                    check=True,
                )

    def test_reject(self) -> None:
        (self.root / "escape").symlink_to(self.root.parent)
        for name in ("../etc", "repo-a/../repo-b", "escape", "plain"):
            self.assertEqual(
                self.invoke("plan", "--project", name, "--task-id", "job").returncode, 2
            )


if __name__ == "__main__":
    unittest.main()

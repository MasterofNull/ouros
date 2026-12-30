#!/usr/bin/env python3
"""Exercise workspace discovery and sandbox boundaries."""

import json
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
                if shutil.which("bwrap") and (git := shutil.which("git")):
                    result = subprocess.run(
                        [*argv, str(Path(git).resolve()), "status"],
                        capture_output=True, text=True, check=False
                    )
                    print(f"{label} bwrap git status exit {result.returncode}", flush=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                if extra:
                    for flag, path in (("--ro-bind", repo / ".git"), ("--bind", admin)):
                        self.assertTrue(any(
                            argv[i:i+3] == [flag, str(path), str(path)] for i in range(len(argv))
                        ))

    def test_reject(self) -> None:
        (self.root / "escape").symlink_to(self.root.parent)
        for name in ("../etc", "repo-a/../repo-b", "escape", "plain"):
            self.assertEqual(
                self.invoke("plan", "--project", name, "--task-id", "job").returncode, 2
            )


if __name__ == "__main__":
    unittest.main()

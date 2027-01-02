#!/usr/bin/env python3
"""Exercise preflight against real workflows and a standalone Git history."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "scripts/governance/ouros-preflight"
workflow_groups = runpy.run_path(str(CLI))["workflow_groups"]


class Preflight(unittest.TestCase):
    def test_real_workflows(self):
        self.assertEqual(workflow_groups(ROOT), [])

    def test_collision(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / ".github/workflows"
            directory.mkdir(parents=True)
            for index, name in enumerate(["Tests", "tests"]):
                (directory / f"{index}.yml").write_text(
                    f"name: {name}\nconcurrency:\n  group: ${{{{  GitHub.Workflow  }}}}-branch\n")
            self.assertEqual(len(workflow_groups(temp)), 1)

    def test_json(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                "-c", "core.hooksPath=/dev/null", *args], cwd=root, check=True,
                               stdout=subprocess.DEVNULL)

            git("init", "-q")
            for path in ["scripts/governance/tier0.d/check-activation-manifest.sh",
                         "scripts/governance/tier0.d/check-ci-test-coverage.sh",
                         "scripts/governance/check-script-header-standards.sh",
                         "nix/modules/core/ouros-cli.nix", "config/harness-first-policy.json"]:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text((ROOT / path).read_text() if path.startswith("config/") else
                                  'mkdir -p "$out/bin"\n' if path.endswith(".nix") else "exit 0\n")
            git("add", ".")
            git("commit", "-qm", "initial")
            git("commit", "--allow-empty", "-qm", "next")
            result = subprocess.check_output([sys.executable, CLI, "--repo", temp, "--base", "HEAD~1", "--json"])
            report = json.loads(result)
            self.assertTrue(report["ok"])
            self.assertEqual(len(report["checks"]), 7)


if __name__ == "__main__":
    unittest.main()

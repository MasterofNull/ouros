#!/usr/bin/env python3
"""Unit tests for ouros-slice-preflight shift-left gate."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "ai/ouros-slice-preflight"


class PreflightTest(unittest.TestCase):
    def test_preflight(self):
        main()


def main():
    with tempfile.TemporaryDirectory() as directory:
        exercise(Path(directory) / "repo", Path(directory) / "bin")


def exercise(repo, tools):
    repo.mkdir()

    def git(*args):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

    git("init")
    (repo / "ruff.toml").write_text('exclude = ["excluded.py"]\n')
    gates = repo / "scripts/governance/tier0.d"
    gates.mkdir(parents=True)
    for gate in ("sterility-leak-guard", "ci-test-coverage", "active-wiring"):
        (gates / f"check-{gate}.sh").write_text("exit 0\n")
    script = repo / "scripts/testing/test-fixture.py"
    script.parent.mkdir()
    script.write_text("#!/usr/bin/env python3\npass\n")
    script.chmod(0o755)
    doc = repo / "docs/harness-first/evidence/2026-12-29-fixture.md"
    doc.parent.mkdir(parents=True)
    headings = """## Objective
## Workflow/Session IDs
## Delegation Decision
## Commands Executed
## Validation Evidence
## Rollback Plan
## Residual Risk
## Hint Feedback
"""
    doc.write_text(headings)

    def check(expected, env=None):
        git("add", "-f", ".")
        result = subprocess.run(
            [sys.executable, CLI, "--repo", repo, "--json"], capture_output=True, check=False, env=env
        )
        report = json.loads(result.stdout)
        assert result.returncode == bool(expected), report
        assert report["ok"] == (not expected), report
        assert expected in "\n".join(report["errors"]), report

    check("")
    doc.write_text(headings.replace("## Hint Feedback", ""))
    check("missing ## Hint Feedback")
    doc.write_text(headings)
    helper = repo / "scripts/ai/lib/helper.py"
    helper.parent.mkdir(parents=True)
    helper.write_text("pass\n")
    script.chmod(0o644)
    check("")
    tools.mkdir()
    for name in ("git", "bash"):
        (tools / name).symlink_to(shutil.which(name))
    check("", dict(os.environ, PATH=str(tools)))
    tool = helper.parent.parent / "ouros-tool"
    tool.write_text("#!/usr/bin/env python3\n")
    check("missing executable bit")
    tool.chmod(0o755)
    tool.write_text("#!/bin/sh\n")
    check("missing env shebang")
    tool.write_text("#!/usr/bin/env python3\n")
    (tool.parent / "ouros-link").symlink_to(tool.name)
    (script.parent / "excluded.py").write_text("import unused\n")
    check("")
    (gates / "check-active-wiring.sh").write_text("exit 7\n")
    check("bash failed (7)")


if __name__ == "__main__":
    unittest.main()

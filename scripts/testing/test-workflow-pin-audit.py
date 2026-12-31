#!/usr/bin/env python3
"""Test workflow pinning and pull request checkout restrictions."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "scripts/governance/ouros-workflow-pin-audit"


class WorkflowPinAudit(unittest.TestCase):
    def audit(self, directory, status):
        result = subprocess.run(
            [AUDIT, "--workflows-dir", directory, "--json"],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_live(self):
        report = self.audit(ROOT / ".github/workflows", 0)
        self.assertIn("review-disposition.yml", report["checked"])

    def test_rejections(self):
        for permissions, step, reason in [
            ("permissions: {}", "uses: actions/checkout@v4", "SHA"),
            ("permissions: {}", "uses: actions/checkout@main", "SHA"),
            ("", "run: true", "permissions"),
            ("permissions: {contents: write}", "run: true", "permissions"),
            ("permissions: read-all", "run: echo ${{ github.head_ref }}", "N8"),
            ("permissions: {}", "run: echo ${{ github.event.pull_request.head.sha }}", "N8"),
            ("permissions: {}", "run: echo " + "${{" * 50000 + " github.head_ref }}", "N8"),
        ] + [
            ("permissions: {}", "run: " + command, "N8")
            for command in (
                'git checkout "$GITHUB_HEAD_REF"',
                "git fetch origin pull/42/head",
                "git fetch origin pull/42/merge",
                "gh pr checkout 42",
                'git fetch origin "$(cat "$GITHUB_EVENT_PATH")"',
                "jq .pull_request.head.sha event.json",
            )
        ] + [
            ("permissions: {}", "uses: actions/checkout@" + "a" * 40 +
             f'\n        with:\n          ref: "{ref}"', "N8")
            for ref in (
                "${{ github.event.pull_request.merge_commit_sha }}",
                "refs/pull/42/merge",
                "refs/pull/42/head",
            )
        ] + [
            ("permissions: {}", "uses: actions/checkout@" + "a" * 40 +
             '\n        with:\n          ref: "${{ github.event.pull_request[\'head\'].sha }}"', "N8"),
        ]:
            with self.subTest(reason=reason, length=len(step)), tempfile.TemporaryDirectory() as directory:
                workflow = f"""on: [push, pull_request_target]
{permissions}
jobs:
  check:
    steps:
      - {step}
"""
                (Path(directory) / "fixture.yaml").write_text(workflow)
                self.assertIn(reason, self.audit(directory, 1)["errors"][0])

    def test_job_override(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "fixture.yml").write_text("""on: pull_request_target
permissions: read-all
jobs:
  check:
    permissions: write-all
    steps:
      - run: echo ok
""")
            self.assertIn("permissions", self.audit(directory, 1)["errors"][0])


if __name__ == "__main__":
    unittest.main()

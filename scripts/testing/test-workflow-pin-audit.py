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
        self.assertIn("flake-cve-autofix.yml", report["checked"])
        self.assertIn("review-disposition.yml", report["checked"])

    def test_rejections(self):
        for permissions, step, reason in [
            ("permissions: {}", "uses: actions/checkout@v4", "SHA"),
            ("permissions: {}", "uses: actions/checkout@main", "SHA"),
            ("permissions: {}", "run: true", "run must be a string"),
            ("permissions: {}", "uses: actions/checkout@" + "a" * 40 +
             '\n        with:\n          repository: owner/project', "N8"),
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
                "${{ github.event.after }}",
                "Main",
                "${{ github.event.pull_request.merge_commit_sha }}",
                "refs/pull/42/merge",
                "refs/pull/42/head",
                "${{ github.event.after }}",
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

    def test_untrusted_inputs(self):
        for event, step in [
            ("workflow_run", 'run: jq -r .workflow_run.head_sha "$GITHUB_EVENT_PATH"\n'
                             '      - run: git -C . fetch origin "$sha"'),
            ("workflow_run", "run: git pull\n      - run: echo ${{ github.event_path }}"),
            ("workflow_run", "run: git switch $(cat $GITHUB_EVENT_PATH)"),
            ("pull_request_target", "env: {REF: '${{ github.event.after }}'}\n        run: git checkout $REF"),
            ("pull_request_target", "run: echo ${{ github.event.after }}"),
            ("workflow_run", "run: echo ${{ github.event.workflow_run.pull_requests[0].head.sha }}"),
            ("workflow_run", "run: git checkout ${{ github.event.workflow_run.head_sha }}"),
            ("workflow_run", "run: echo ${{ github.event.workflow_run.head_branch }}"),
            ("workflow_run", "with: {repo: '${{ github.event.workflow_run.head_repository }}'}"),
            ("workflow_run", "run: git fetch $(cat $GITHUB_EVENT_PATH)"),
        ]:
            with self.subTest(step=step), tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "fixture.yml").write_text(f"""on: {event}
permissions: read-all
jobs:
  check:
    steps:
      - {step}
""")
                self.assertIn("N8", self.audit(directory, 1)["errors"][0])

    def test_workflow_wide_n8(self):
        for jobs in [
            "    env: {PATH_JSON: '${{ github.event_path }}'}\n    steps:\n      - run: git fetch",
            "    steps:\n      - run: cat $GITHUB_EVENT_PATH\n  next:\n    steps:\n      - run: git fetch",
            "    env: {DATA: '${{ toJSON(github.event) }}'}\n    steps:\n      - run: git fetch",
            "    steps:\n      - run: |\n          cat $GITHUB_EVENT_PATH\n          git \\\n            fetch",
            "    steps:\n      - run: git clone $(cat $GITHUB_EVENT_PATH)",
        ]:
            with self.subTest(jobs=jobs), tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "fixture.yml").write_text("on: workflow_run\njobs:\n  check:\n" + jobs)
                self.assertIn("N8 untrusted PR head reference", self.audit(directory, 1)["errors"][0])

    def test_workflow_run_requires_sha(self):
        for indent in ("    ", "      - "):
            with self.subTest(indent=indent), tempfile.TemporaryDirectory() as directory:
                steps = "    steps:\n" if indent.endswith("- ") else ""
                (Path(directory) / "fixture.yml").write_text(
                    f"on: workflow_run\njobs:\n  check:\n{steps}{indent}uses: owner/repo@v1\n"
                )
                self.assertTrue(self.audit(directory, 1)["errors"])

    def test_reusable_job(self):
        for event in ("workflow_run", "pull_request_target"):
            with self.subTest(event=event), tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "fixture.yml").write_text(f"""on: {event}
permissions: read-all
jobs:
  check:
    uses: owner/repo/.github/workflows/check.yml@{"a" * 40}
""")
                self.assertEqual(["fixture.yml"], self.audit(directory, 0)["checked"])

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

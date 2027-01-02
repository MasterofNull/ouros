#!/usr/bin/env python3
"""Check merge queue workflows and required CodeQL jobs."""

from pathlib import Path
import unittest

import yaml


def workflow(name):
    path = Path(__file__).resolve().parents[2] / ".github/workflows" / f"{name}.yml"
    spec = yaml.safe_load(path.read_text())
    return spec


class MergeQueue(unittest.TestCase):
    def test_gitleaks(self):
        spec = workflow("gitleaks")
        self.assertIn("merge_group", spec.get("on", spec.get(True)))
        self.assertIn("|| github.ref", spec["concurrency"]["group"])
        steps = spec["jobs"]["scan"]["steps"]
        self.assertTrue(any("gitleaks detect" in step.get("run", "") for step in steps))
        upload = next(step for step in steps if step.get("name") == "Upload SARIF")
        self.assertIn("&& github.event_name != 'merge_group' &&", upload["if"])
        for step in steps:
            if "uses" in step:
                self.assertRegex(step["uses"], r"^[^@]+@[0-9a-f]{40}$")

    def test_codeql(self):
        spec = workflow("codeql")
        self.assertIn("merge_group", spec.get("on", spec.get(True)))
        self.assertIn("github.ref", spec["concurrency"]["group"])
        job = spec["jobs"]["analyze"]
        self.assertEqual(job["name"], "Analyze (${{ matrix.language }})")
        self.assertCountEqual(job["strategy"]["matrix"]["language"],
                              ["python", "actions", "javascript-typescript", "rust"])


if __name__ == "__main__":
    unittest.main()

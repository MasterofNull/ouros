#!/usr/bin/env python3
"""Check exhaustive model counts and injected counterexamples."""
import json
import subprocess
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "governance/ouros-state-verify"


class StateVerify(unittest.TestCase):
    def test_clean(self) -> None:
        run = subprocess.run([CLI, "--json"], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0)
        report = json.loads(run.stdout)
        self.assertEqual(report["status"], "pass")
        for name, edges in (("task_lease", 40), ("boot_verify", 3)):
            self.assertEqual(report["models"][name], {
                "states_explored": 4, "transitions": edges, "violations": 0,
            })

    def test_injections(self) -> None:
        for bug, name, trace in (
            ("mutual_exclusion", "task_lease", ["expired", "acquire(a)", "a", "acquire(b)", "ab"]),
            ("fail_open", "boot_verify", ["pending", "start", "probing", "failed_units > 0", "healthy"]),
        ):
            with self.subTest(bug=bug):
                run = subprocess.run([CLI, "--json", "--inject-bug", bug], capture_output=True, check=False)
                self.assertEqual(run.returncode, 2)
                report = json.loads(run.stdout)
                self.assertEqual(report["status"], "fail")
                model = report["models"][name]
                self.assertGreater(model["violations"], 0)
                self.assertEqual(model["counterexample"], trace)


if __name__ == "__main__":
    unittest.main()

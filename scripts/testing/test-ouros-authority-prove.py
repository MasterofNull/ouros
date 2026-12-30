#!/usr/bin/env python3
"""Exercise authority decisions and proof rejection."""

import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import cast

CLI = Path(__file__).resolve().parents[1] / "governance/ouros-authority-prove"
POLICY = runpy.run_path(str(CLI))


class AuthorityTest(unittest.TestCase):
    def test_exhaustive(self) -> None:
        result = subprocess.check_output([sys.executable, str(CLI), "--json"])
        self.assertEqual(
            json.loads(result),
            {
                "status": "pass",
                "cases_checked": 64,
                "violations": 0,
                "lean_sorry_count": 0,
            },
        )

    def test_receipt(self) -> None:
        publish = cast(
            Callable[[str, str, str, str], bool], POLICY["can_publish_receipt"]
        )
        self.assertFalse(publish("a", "a", "x", "x"))
        self.assertFalse(publish("a", "b", "x", "y"))

    def test_execution(self) -> None:
        execute = cast(Callable[[str, str], bool], POLICY["can_execute"])
        self.assertFalse(execute("agent", "irreversible"))

    def test_injection(self) -> None:
        source = CLI.parents[2] / "formal/ouros-authority/Authority.lean"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Authority.lean"
            path.write_text(source.read_text() + "example : True := by sorry\n")
            result = subprocess.run(
                [sys.executable, str(CLI), "--json", "--source", str(path)],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["lean_sorry_count"], 1)


if __name__ == "__main__":
    unittest.main()

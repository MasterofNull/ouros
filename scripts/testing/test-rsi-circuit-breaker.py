#!/usr/bin/env python3
"""Exercise persisted RSI circuit limits and dispatch wiring."""
import ast
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/ai/lib"))
from rsi_circuit_breaker import check_and_record, delegate_outcome


class Breaker(unittest.TestCase):
    def test_limits(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {}, clear=True):
            def check(outcome="attempt", tokens=0):
                return check_and_record("incident", tokens, outcome, Path(root) / "state", max_tokens=10)

            for count in (1, 2):
                self.assertTrue(check()["allowed"])
                self.assertEqual(check("failure", 5)["attempts"], count)
            blocked = check()
            self.assertFalse(blocked["allowed"])
            self.assertTrue(blocked["circuit_open"])
            self.assertEqual(blocked["reason"], "max_attempts_exceeded")
            self.assertEqual(check("success")["attempts"], 0)
            self.assertTrue(check()["allowed"])
            self.assertEqual(check(tokens=1)["reason"], "token_budget_exceeded")

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"RSI_RUNTIME_DIR": root}, clear=True):
            check_and_record("incident", outcome="failure")
            outcome = delegate_outcome("rsi_stalled")
            self.assertEqual(outcome, "failure")
            self.assertEqual(check_and_record("incident", outcome=outcome)["attempts"], 2)
            self.assertFalse(check_and_record("incident")["allowed"])
            self.assertTrue((Path(root) / "rsi-circuit-breaker.json").exists())

    def test_dispatch(self):
        tree = ast.parse((ROOT / "scripts/automation/prsi-orchestrator.py").read_text())
        self.assertTrue(any(isinstance(n, ast.Import) and n.names[0].name == "rsi_circuit_breaker"
                            for n in tree.body))
        dispatch = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "cmd_rsi_dispatch")
        calls = sorted((n.lineno, ast.unparse(n.func)) for n in ast.walk(dispatch) if isinstance(n, ast.Call))
        breaker = "rsi_circuit_breaker.check_and_record"
        self.assertEqual([name for _, name in calls if name in (breaker, "_run_rsi_delegate")],
                         [breaker, "_run_rsi_delegate", breaker])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Exercise persisted RSI circuit limits and dispatch wiring."""
import ast
import runpy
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

    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {"PRSI_INCIDENTS_FILE": str(Path(root) / "incidents")}, clear=True))
        self.fixture = runpy.run_path(str(ROOT / "scripts/testing/test-rsi-requeue.py"))
        self.addCleanup(self.fixture["_INCIDENTS_TMP"].cleanup)
        self.prsi = self.fixture["prsi"]

    def test_passthrough(self):
        for _ in range(2):
            self.prsi._circuit("id", 3, 1, "failure")
        self.assertTrue(self.prsi._circuit("id", 3)["allowed"])
        with patch.dict(os.environ, OUROS_RSI_MAX_ATTEMPTS="2"):
            self.assertTrue(self.prsi._circuit("id", 3)["circuit_open"])

    def test_isolation(self):
        check_and_record("id", 10)
        with tempfile.TemporaryDirectory() as other, patch.dict(
                os.environ, PRSI_INCIDENTS_FILE=str(Path(other) / "incidents")):
            self.assertEqual(check_and_record("id")["tokens_total"], 0)
        self.assertEqual(check_and_record("id")["tokens_total"], 10)

    def test_requeue_reset(self):
        case = self.fixture["Requeue"]("test_requeue")
        self.addCleanup(case.doCleanups)
        case.setUp()
        for _ in range(2):
            check_and_record("rsi-test", 10, "failure")
        self.assertTrue(check_and_record("rsi-test")["circuit_open"])
        case.test_requeue()
        result = check_and_record("rsi-test")
        self.assertTrue(result["allowed"])
        self.assertEqual((result["attempts"], result["tokens_total"]), (0, 0))

    def test_default_directory(self):
        import rsi_paths

        with patch.dict(os.environ, {}, clear=True):
            ledger = rsi_paths.incidents_path()
            with patch.object(rsi_paths, "incidents_path", return_value=ledger), patch.object(Path, "mkdir", autospec=True) as mkdir:
                with patch.object(Path, "open", side_effect=PermissionError):
                    with self.assertRaises(PermissionError):
                        check_and_record("default")
                self.assertEqual(mkdir.call_args.args, (ledger.parent,))
                self.assertEqual(mkdir.call_count, 1)

    def test_stall_after_reservation(self):
        import fcntl

        case = self.fixture["Dispatch"]("runTest")
        self.addCleanup(case.doCleanups)
        case.setUp()
        prsi = self.prsi
        prsi._save_queue({"actions": [self.fixture["row"]()]})
        merge = prsi._merge_save
        state = prsi.PRSI_STATE_PATH

        def checked_merge(*args):
            with state.with_name(state.name + ".lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return merge(*args)

        with patch.object(prsi, "_merge_save", side_effect=checked_merge) as saved, patch.object(
                prsi, "_circuit", return_value={"circuit_open": True, "reason": "limit"}):
            case.dispatch({})
        saved.assert_called_once()
        self.assertEqual(case.rows()["r1"]["status"], "rsi_stalled")

    def test_dispatch(self):
        tree = ast.parse((ROOT / "scripts/automation/prsi-orchestrator.py").read_text())
        self.assertTrue(any(isinstance(n, ast.Import) and n.names[0].name == "rsi_circuit_breaker"
                            for n in tree.body))
        dispatch = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "cmd_rsi_dispatch")
        calls = sorted((n.lineno, ast.unparse(n.func)) for n in ast.walk(dispatch) if isinstance(n, ast.Call))
        breaker = "_circuit"
        self.assertEqual([name for _, name in calls if name in (breaker, "_run_rsi_delegate")],
                         [breaker, "_run_rsi_delegate", breaker])


if __name__ == "__main__":
    unittest.main()

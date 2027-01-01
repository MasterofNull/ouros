#!/usr/bin/env python3
"""Regression tests for Layer 4 workflow, policy and maintenance checks."""

import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import patch

from harness_qa.phases import phase0


class PhaseZero(unittest.TestCase):
    ctx = SimpleNamespace(repo_root=Path(__file__).resolve().parents[2],
                          hybrid_url="mock", hybrid_coordinator_url="mock", api_key="")

    def test_dag(self):
        for code in (404, 200):
            with patch.object(phase0, "http_get", return_value=(code, "")) as get:
                result, = phase0._check_dag_executor(self.ctx)
                get.assert_called_once_with(
                    "mock/workflow/run/healthcheck-probe/execute/status",
                    timeout=20, headers={"X-API-Key": ""})
                self.assertEqual(result.status.value, "PASS")

    def test_auth(self):
        path = str(self.ctx.repo_root / "ai-stack/mcp-servers")
        original = importlib.util.module_from_spec

        def load(spec):
            self.assertIn(path, sys.path)
            sys.path.append("concurrent")
            return original(spec)

        for initial in ([], [path]):
            with patch.object(phase0, "http_json", return_value=None), \
                    patch.object(sys, "path", initial + sys.path.copy()),                     patch.object(importlib.util, "module_from_spec", load):
                before = sys.path.copy()
                result = phase0._check_s2_tool_auth_policy(self.ctx)[-2]
                self.assertEqual(result.status.value, "PASS", result.reason)
                self.assertEqual(sys.path, before + ["concurrent"])

    def test_brief_rewrites_unwritable_home(self):
        brief = dict(schema_version=1, maintenance_score=90, layers={}, owner_actions=[])
        with patch.dict(os.environ, HOME="/nonexistent"),                 patch.object(phase0._subprocess, "run",
                             return_value=CompletedProcess([], 0, json.dumps(brief))) as run:
            result, = phase0._check_maintenance_brief(self.ctx)
            home = run.call_args.kwargs["env"]["HOME"]
            self.assertTrue(os.path.isdir(home) and os.access(home, os.W_OK))
            self.assertEqual(result.status.value, "PASS", result.reason)

    def test_brief_stderr_propagated(self):
        proc = CompletedProcess([], 1, "", "permission denied")
        with patch.object(phase0._subprocess, "run", return_value=proc):
            result, = phase0._check_maintenance_brief(self.ctx)
            self.assertEqual(result.status.value, "FAIL")
            self.assertIn("permission denied", result.reason)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Hermetic HTTP tests for dashboard/backend/api/routes/netwatch.py."""
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dashboard/backend"))
from api.routes import netwatch

app = FastAPI()
app.include_router(netwatch.router, prefix="/api")
path = "/api/security/egress"


class NetwatchTest(unittest.TestCase):
    def setUp(self):
        netwatch._cache.clear()
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.client = self.enterContext(TestClient(app))
        self.run_cli = self.enterContext(patch.object(netwatch.subprocess, "run"))

    def get(self, suffix=""):
        response = self.client.get(path + suffix)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_snapshots(self):
        os.environ["OUROS_NETWATCH_BIN"] = "stub"
        self.run_cli.side_effect = [
            subprocess.CompletedProcess([], 0, '{"summary":{"flows":1},"flows":[{"id":1}]}'),
            subprocess.CompletedProcess([], 0, '{"summary":{"flows":0},"ebom":[] }'),
        ]
        active = self.get()
        self.assertTrue(active["available"])
        self.assertEqual(active["flows"], [{"id": 1}])
        self.assertEqual(active["activity_state"], "ACTIVE_TRAFFIC")
        self.assertEqual(self.get(), active)
        idle = self.get("/ebom")
        self.assertEqual(idle["ebom"], [])
        self.assertEqual(idle["activity_state"], "IDLE_HEARTBEAT")
        self.assertEqual(self.get("/ebom"), idle)
        self.assertEqual(self.run_cli.call_count, 2)
        self.run_cli.assert_called_with(
            ["stub", "--live-proc", "--json", "--ebom"],
        capture_output=True,
        text=True,
        timeout=5.0,
        check=False,
        )

    def test_missing(self):
        with patch.object(netwatch.shutil, "which", return_value=None):
            self.assertFalse(self.get()["available"])
            self.assertEqual(self.get()["activity_state"], "UNAVAILABLE")
            self.run_cli.assert_not_called()

    def test_retry(self):
        os.environ["OUROS_NETWATCH_BIN"] = "stub"
        self.run_cli.side_effect = [
            subprocess.TimeoutExpired("stub", 5),
            subprocess.CompletedProcess([], 1),
            subprocess.CompletedProcess([], 0, "invalid"),
            subprocess.CompletedProcess([], 0, '{"summary":{"flows":0}}'),
        ]
        for _ in range(3):
            self.assertEqual(self.get()["activity_state"], "UNAVAILABLE")
        self.assertTrue(self.get()["available"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Unit tests for Wave 3 security hardening and escape guards."""
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dashboard/backend/api/routes"))
import firewall

app = FastAPI()
app.include_router(firewall.router)


class WaveThree(unittest.TestCase):
    def test_rules(self):
        failure = (-1, "partial", "missing")
        with patch.object(firewall, "run_privileged_read_command", AsyncMock(return_value=failure)):
            result = TestClient(app).get("/rules").json()
        self.assertIs(result["available"], False)
        self.assertIsNone(result["rules"])
        self.assertTrue(result["error"])

    def test_writes(self):
        with patch.dict("os.environ", HYBRID_COORDINATOR_API_KEY="fixture"), TestClient(app) as client:
            for method, path, body in (
                ("POST", "/captive-portal/enable", {}),
                ("POST", "/captive-portal/disable", None),
                ("POST", "/crowdsec/control", {"action": "pause"}),
                ("DELETE", "/crowdsec/decisions/1", {"confirm": True}),
                ("POST", "/quick-action/open-http", {"confirm": True}),
            ):
                with self.subTest(path=path):
                    response = client.request(method, path, json=body)
                    self.assertEqual(response.status_code, 403)

    def test_ssh(self):
        config = (ROOT / "nix/hosts/ouros-vm/default.nix").read_text()
        for setting in ("PasswordAuthentication", "KbdInteractiveAuthentication"):
            self.assertIn(f"services.openssh.settings.{setting} = false;", config)

    def test_guards(self):
        rules = runpy.run_path(str(ROOT / "scripts/system/ouros-review-escape"))["RULES"]
        for name in ("truthfulness_fallback", "cache_concurrency", "isolation_privilege", "output_parity"):
            self.assertIn(name + "_escape", rules)


if __name__ == "__main__":
    unittest.main()

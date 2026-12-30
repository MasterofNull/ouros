#!/usr/bin/env python3
"""Test public agent discovery."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from dashboard.backend.api.routes import a2a


class DiscoveryTest(unittest.TestCase):
    def test_discovery(self) -> None:
        app = FastAPI()
        app.include_router(a2a.router)
        with TestClient(app) as client, patch.dict(os.environ, {"OUROS_CODEX_AVAILABLE": "1"}):
            for path in ("/.well-known/agent.json", "/api/a2a/agents"):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn("/home/", response.text)
                self.assertNotIn("worktrees/", response.text)
                data = response.json()
                if path.startswith("/.well-known"):
                    keys = {
                        "name", "description", "version", "capabilities", "skills",
                        "authentication", "defaultInputModes", "defaultOutputModes", "agents",
                    }
                    self.assertLessEqual(keys, data.keys())
                lanes = {lane["name"]: lane for lane in data["agents"]}
                self.assertEqual(set(lanes), {"codex", "gemini", "claude", "local-qwen"})
                self.assertEqual(lanes["codex"]["status"], "available")
                with patch.dict(os.environ, {"OUROS_CODEX_AVAILABLE": "0"}):
                    updated = client.get(path).json()["agents"]
                    self.assertEqual(updated[0]["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()

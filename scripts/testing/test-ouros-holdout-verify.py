#!/usr/bin/env python3
"""Unit tests for ouros-holdout-verify Gherkin holdout scenario runner."""
import http.client
import json
import runpy
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, Mock, patch


class Handler(BaseHTTPRequestHandler):
    status = 200
    body = b'{"simulated":false}'

    def do_GET(self):
        self.send_response(self.status)
        self.end_headers()
        self.wfile.write(self.body)

    def log_message(self, format: str, *args: Any):
        pass


class Holdout(unittest.TestCase):
    def invoke(self, expected: int, *args: str) -> list[dict[str, str]]:
        runner = Path(__file__).with_name("ouros-holdout-verify")
        result = subprocess.run([sys.executable, str(runner), "--json", *args],
                                capture_output=True, check=False)
        self.assertEqual(result.returncode, expected, result.stderr)
        return json.loads(result.stdout)

    def test_list(self):
        rows = self.invoke(0, "--list")
        self.assertEqual({row["file"] for row in rows},
                         {"command-center.feature", "help-center.feature", "netwatch-egress.feature"})

    def test_dry_run(self):
        self.invoke(0, "--dry-run")
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "bad.feature").write_text("Feature: incomplete")
            self.invoke(1, "--dry-run", "--directory", folder)

    def test_netwatch(self):
        verify = runpy.run_path(str(Path(__file__).with_name("ouros-holdout-verify")))["verify"]
        with patch.dict(verify.__globals__, {"urlopen": MagicMock()}) as scope:
            response = scope["urlopen"].return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"available":true}'
            with self.assertRaises(ValueError):
                verify(Mock(dashboard_url="http://localhost"), "Netwatch", "/api/security/egress", "egress")

    def test_http_exception(self):
        module = runpy.run_path(str(Path(__file__).with_name("ouros-holdout-verify")))
        with patch.dict(module["main"].__globals__, {"urlopen": Mock(side_effect=http.client.IncompleteRead(b""))}), patch.object(sys, "argv", ["runner", "--live", "--dashboard-url", "http://localhost", "--help-center-url", "http://localhost"]), patch("builtins.print"), patch("subprocess.run") as run:
            run.return_value.stdout = b'{"ok":true}'
            self.assertEqual(module["main"](), 1)

    def test_search(self):
        item = {"id": "manual", "title": "Ouros", "category": "guide", "snippet": "text", "score": 1}
        with tempfile.TemporaryDirectory() as folder, HTTPServer(("127.0.0.1", 0), Handler) as server:
            (Path(folder) / "search.feature").write_text(
                "Feature: help\nScenario: search\nGiven Help\nWhen /api/search?q=ouros\nThen search\n")
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                for missing in (None, "id", "title", "category"):
                    with self.subTest(missing=missing):
                        row = {key: value for key, value in item.items() if key != missing}
                        Handler.status = 200
                        Handler.body = json.dumps({"results": [row]}).encode()
                        rows = self.invoke(int(missing is not None), "--live", "--directory", folder,
                                           "--help-center-url", f"http://127.0.0.1:{server.server_port}")
                        self.assertEqual(rows[0]["status"], "FAIL" if missing else "PASS")
            finally:
                server.shutdown()
                thread.join()

    def test_live(self):
        with tempfile.TemporaryDirectory() as folder, HTTPServer(("127.0.0.1", 0), Handler) as server:
            (Path(folder) / "mock.feature").write_text(
                "Feature: mock\nScenario: health\nGiven Dashboard\nWhen /health\nThen real JSON\n")
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                for target, check, body in [("/index.html", "index", b"<html>"), ("/api/doc", "docs", b'{"title":"Manual","html":"text"}')]:
                    Handler.status, Handler.body = 200, body
                    (Path(folder) / "mock.feature").write_text(
                        f"Feature: mock\nScenario: help\nGiven Help\nWhen {target}\nThen {check}\n")
                    self.invoke(0, "--live", "--directory", folder, "--help-center-url", base)
                (Path(folder) / "mock.feature").write_text(
                    "Feature: mock\nScenario: health\nGiven Dashboard\nWhen /health\nThen real JSON\n")
                for status, body, expected in [(200, b'{"mock":""}', 0),
                                               (200, b'{"available":false}', 1),
                                               (200, b'{"pending":true}', 1),
                                               (200, b'{"activity_state":"UNAVAILABLE"}', 1), (503, b'{}', 1),
                                               (200, b'bad', 1), (200, b'{"simulated":true}', 1)]:
                    Handler.status, Handler.body = status, body
                    rows = self.invoke(expected, "--live", "--directory", folder,
                                       "--dashboard-url", f"http://127.0.0.1:{server.server_port}")
                    self.assertEqual(rows[0]["status"], "FAIL" if expected else "PASS")
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()

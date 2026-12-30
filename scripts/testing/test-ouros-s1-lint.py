#!/usr/bin/env python3
"""Unit tests for ouros-s1-lint System-1 pre-review linter."""
import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

CLI = Path(__file__).resolve().parents[1] / "ai" / "ouros-s1-lint"


class ReplyServer(HTTPServer):
    payload: dict | None = None
    reply: dict | None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        assert isinstance(self.server, ReplyServer)
        self.server.payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        message = {"content": json.dumps(self.server.reply)}
        self.send_response(200)
        if self.server.reply is None:
            self.send_header("Content-Length", "100")
            self.end_headers()
            return
        self.end_headers()
        self.wfile.write(json.dumps({"choices": [{"message": message}]}).encode())


class LintTest(unittest.TestCase):
    def setUp(self):
        self.server = ReplyServer(("127.0.0.1", 0), Handler)
        self.server.reply = {"verdict": "PASS", "findings": []}
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def lint(self, code, *flags, diff: str | None = "+change", url=None):
        with tempfile.NamedTemporaryFile() as source:
            source.write((diff or "").encode())
            source.flush()
            inputs = ["--diff-file", source.name] if diff is not None else []
            endpoint = url or f"http://127.0.0.1:{self.server.server_port}/v1/chat/completions"
            result = subprocess.run([sys.executable, CLI, "--json", *inputs,
                                     "--timeout", "2", *flags],
                                    check=False, env={**os.environ, "OUROS_S1_URL": endpoint},
                                    capture_output=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout)

    def test_truncated_http(self):
        self.server.reply = None
        self.assertEqual(self.lint(0)["status"], "unavailable")

    def test_land_advisory(self):
        source = CLI.with_name("aq-land").read_text()
        block = next(node for node in ast.walk(ast.parse(source))
                     if isinstance(node, ast.If) and ast.unparse(node.test) == "a.s1_lint")
        defaults = [node for node in ast.walk(ast.parse(source))
                    if isinstance(node, ast.Assign)
                    and ast.unparse(node.targets[0]) == "a.worktree"
                    and block.lineno - 10 < node.lineno < block.lineno]
        handler = compile(ast.Module(body=[*defaults, *block.body], type_ignores=[]), "aq-land", "exec")
        for code, status, expected in [(1, "findings", "reported findings (exit 1)"),
                                       (1, None, "unavailable"),
                                       (1, "unavailable", "unavailable"),
                                       (0, "unavailable", "unavailable"),
                                       (2, "error", "unavailable")]:
            output = io.StringIO()
            stdout = json.dumps({"status": status}) if status else ""
            result = subprocess.CompletedProcess([], code, stdout)
            for worktree in (CLI.parent, None):
                output.seek(0)
                output.truncate()
                with patch("subprocess.run", return_value=result) as run, contextlib.redirect_stderr(output):
                    args = types.SimpleNamespace(worktree=worktree)
                    cwd = CLI.parents[1]
                    with patch("os.getcwd", return_value=str(cwd)):
                        types.FunctionType(handler, {"ROOT": CLI.parents[2], "sys": sys, "os": os, "a": args})()
                argv = run.call_args.args[0]
                self.assertEqual(argv[-2:], ["--repo", str(worktree or cwd)])
                message = "[aq-land] advisory S1 lint " + expected
                if expected == "unavailable":
                    self.assertEqual(output.getvalue(), message + "\n")
                else:
                    self.assertIn(message, output.getvalue())
                    self.assertNotIn("unavailable", output.getvalue())

    def test_staged(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            (Path(repo) / "staged.txt").write_text("change\n")
            subprocess.run(["git", "add", "staged.txt"], cwd=repo, check=True)
            result = self.lint(0, "--repo", repo, "--staged", diff=None)
            self.assertEqual(result["verdict"], "PASS")
            self.assertIn("staged.txt", json.dumps(self.server.payload))

    def test_slot_bound(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            (Path(repo) / "staged.txt").write_text("change\n" * 1500)
            subprocess.run(["git", "add", "staged.txt"], cwd=repo, check=True)
            self.lint(0, "--repo", repo, "--staged", diff=None)
        payload = self.server.payload
        assert payload is not None
        self.assertEqual(payload.get("max_tokens"), 512)
        prompt = payload["messages"][1]["content"]
        self.assertLessEqual(len(prompt), 3840)
        self.assertTrue(prompt.endswith("[Diff truncated]"))

    def test_pass(self):
        self.assertEqual(self.lint(0)["verdict"], "PASS")
        payload = self.server.payload
        assert payload is not None
        self.assertIs(payload["chat_template_kwargs"]["enable_thinking"], False)
        self.assertEqual(payload["response_format"]["type"], "json_schema")
        self.assertIs(payload["response_format"]["json_schema"]["strict"], True)

    def test_high(self):
        findings = [{"severity": "HIGH", "file": "a", "issue": "bug"}]
        for verdict in ("FAIL", "WARN"):
            self.server.reply = {"verdict": verdict, "findings": findings}
            self.assertEqual(self.lint(1)["findings"], findings)

    def test_empty(self):
        self.lint(0, diff="")
        self.assertIsNone(self.server.payload)

    def test_unreachable(self):
        with HTTPServer(("127.0.0.1", 0), Handler) as offline:
            url = f"http://127.0.0.1:{offline.server_port}"
        self.assertEqual(self.lint(0, url=url)["status"], "unavailable")
        self.assertEqual(self.lint(2, "--fail-closed", url=url)["status"], "unavailable")

    def test_invalid_response(self):
        self.server.reply = {"verdict": "PASS", "findings": [{}]}
        self.assertEqual(self.lint(2, "--fail-closed")["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()

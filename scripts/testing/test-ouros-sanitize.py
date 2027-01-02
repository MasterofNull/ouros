#!/usr/bin/env python3
"""Exercise the ouros-sanitize command-line interface."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "security/ouros-sanitize"


class Sanitize(unittest.TestCase):
    def run_cli(self, *args, path=""):
        return json.loads(subprocess.check_output(
            [sys.executable, CLI, *args, "--json"], env={"PATH": path}
        ))

    def test_url(self):
        result = self.run_cli("url", "https://example.org/a?utm_x=1&q=a%20b&q=&si=x#frag")
        self.assertEqual(result["sanitized"], "https://example.org/a?q=a%20b&q=#frag")
        self.assertEqual(result["removed_params"], ["utm_x", "si"])

    def test_dry_run(self):
        with tempfile.TemporaryDirectory() as directory:
            tool = Path(directory, "mat2")
            tool.touch(mode=0o755)
            result = self.run_cli("file", __file__, "--dry-run", path=directory)
            self.assertEqual(result["command"][1], "--inplace")

    def scrub(self, name, data, tools):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory, name)
            target.write_bytes(data)
            marker = Path(directory, "calls")
            for tool, status in tools.items():
                stub = Path(directory, tool)
                stub.write_text(f'#!/bin/sh\necho {tool} >> "$CALLS"\nexit {status}\n')
                stub.chmod(0o755)
            result = subprocess.run(
                [sys.executable, CLI, "file", target], check=False, capture_output=True,
                text=True, env={"PATH": directory, "CALLS": str(marker)},
            )
            return result, marker.read_text().splitlines() if marker.exists() else []

    def test_pdf_refusal(self):
        result, calls = self.scrub("sample.PDF", b"%PDF-", {"exiftool": 0})
        self.assertEqual((result.returncode, calls), (2, []))
        self.assertIn("mat2", result.stderr)
        self.assertIn("reversible", result.stderr)

    def test_pdf_fallback(self):
        result, calls = self.scrub("sample.bin", b"%PDF-", {"mat2": 1, "exiftool": 0})
        self.assertEqual((result.returncode, calls), (2, ["mat2"]))

    def test_fallback(self):
        result, calls = self.scrub("sample.jpg", b"image", {"mat2": 1, "exiftool": 0})
        self.assertEqual((result.returncode, calls), (0, ["mat2", "exiftool"]))

    def test_missing_tools(self):
        result, calls = self.scrub("sample.jpg", b"image", {})
        self.assertEqual((result.returncode, calls), (2, []))
        self.assertIn("Install mat2 or exiftool", result.stderr)

    def test_rpz(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory, "domains")
            output = Path(directory, "zone")
            source.write_text("# list\n\n0.0.0.0 Ads.example. other.example # host\na..b\n-foo.net\nx.net;bad\n$INCLUDE file\n")
            result = self.run_cli("rpz", "--input", source, "--output", output)
            self.assertEqual((result["accepted"], result["rejected"]), (2, 4))
            self.assertGreater(int(output.read_text().split(" SOA ")[1].split()[2]), 1)
            self.assertEqual(output.stat().st_mode & 0o777, 0o644)
            output.chmod(0o640)
            self.run_cli("rpz", "--input", source, "--output", output)
            self.assertEqual(output.stat().st_mode & 0o777, 0o640)
            before = set(Path(directory).iterdir())
            with self.assertRaises(subprocess.CalledProcessError):
                subprocess.check_output(
                    [sys.executable, CLI, "rpz", "--input", source, "--output", directory],
                    stderr=subprocess.PIPE,
                )
            self.assertEqual(set(Path(directory).iterdir()), before)
            self.assertIn("other.example CNAME .", output.read_text())
            self.assertIn("ads.example CNAME .\n*.ads.example CNAME .\n", output.read_text())


if __name__ == "__main__":
    unittest.main()

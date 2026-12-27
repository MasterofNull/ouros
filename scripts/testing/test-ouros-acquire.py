#!/usr/bin/env python3
"""Offline unit tests for ouros-acquire CLI, catalog resolution, integrity, and containment."""
import hashlib
import io
import os
import runpy
from unittest.mock import patch
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "system/ouros-acquire"


class Acquisition(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.catalog = self.root / "catalog"
        self.target = self.root / "models"
        self.file = self.root / "model.gguf"
        self.data = b"GGUFdata"
        self.file.write_bytes(self.data)
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.entry = {
            "id": "model",
            "name": "Model",
            "kind": "gguf-model",
            "source_url": "https://example.org/model",
            "auth_mode": "browser-guided",
            "expected_filename": self.file.name,
            "sha256": self.digest,
            "magic_header": "GGUF",
            "min_ram_gb": 4,
            "min_vram_gb": 2,
            "target_root": "models",
            "target_subpath": "sub/model.gguf",
        }
        self.save()

    def save(self):
        self.catalog.write_text(
            json.dumps({"schema_version": "1.0", "entries": [self.entry]})
        )

    def cli(self, *args: str, fail: bool = False) -> str:
        result = subprocess.run(
            [sys.executable, CLI, "--catalog", self.catalog, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        )
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stdout

    def test_fit(self):
        for ram, vram, fit in [
            ("4", "2", "Fits"),
            ("4", "1", "CPU-Only"),
            ("3", "2", "Exceeds RAM"),
        ]:
            rows = json.loads(
                self.cli("list", "--json", "--ram-gb", ram, "--vram-gb", vram)
            )
            self.assertEqual(rows[0]["fit"], fit)

    def test_verify(self):
        args = ("verify", str(self.file))
        self.cli(*args, "--id", "model")
        self.cli(*args, "--max-bytes", "1", fail=True)
        self.cli(*args, "--magic", "JSON", fail=True)
        self.file.write_bytes(b"{}")
        self.cli(
            *args, "--magic", "JSON", "--sha256", hashlib.sha256(b"{}").hexdigest()
        )
        self.cli(*args, "--magic", "GGUF", fail=True)
        self.cli(*args, "--id", "model", fail=True)

    def watch(self, fail: bool = False):
        with patch.object(sys, "argv", [
            str(CLI), "--catalog", str(self.catalog), "watch", "model",
            "--no-open", "--downloads-dir", str(self.root),
            "--target-root-override", f"models={self.target}",
            "--timeout", "0.15", "--poll-interval", "0.01",
        ]), patch("os.geteuid", return_value=1000), patch("builtins.print"):
            if fail:
                with self.assertRaises(ValueError):
                    runpy.run_path(str(CLI))["main"]()
            else:
                runpy.run_path(str(CLI))["main"]()

    def test_root(self):
        with patch("os.geteuid", return_value=0), self.assertRaisesRegex(ValueError, "must not run as root"):
            runpy.run_path(str(CLI))["watch"](None, self.entry)

    def test_catalog(self):
        shipped = CLI.parents[2] / "config/acquire-catalog.json"
        catalog = runpy.run_path(str(CLI))["catalog"]
        self.assertEqual(catalog(shipped)["icons"]["magic_header"], "ZIP")
        binary = self.root / "bin/ouros-acquire"
        binary.parent.mkdir()
        binary.write_bytes(CLI.read_bytes())
        packaged = self.root / "share/ouros/acquire-catalog.json"
        packaged.parent.mkdir(parents=True)
        packaged.write_bytes(self.catalog.read_bytes())
        with patch.dict(os.environ, {}, clear=True):
            self.assertIn("model", runpy.run_path(str(binary))["catalog"](None))
        self.entry["sha256"] = 42
        self.save()
        with self.assertRaisesRegex(ValueError, "sha256"):
            catalog(self.catalog)

    def test_zip(self):
        self.file.write_bytes(b"PK\x03\x04")
        self.cli("verify", str(self.file), "--magic", "ZIP")
        self.file.write_bytes(b"<html>")
        self.cli("verify", str(self.file), "--magic", "ZIP", fail=True)

    def test_stream(self):
        self.entry.update(auth_mode="public")
        self.save()
        module = runpy.run_path(str(CLI))
        main = module["main"]
        main.__globals__["LIMIT"] = 8
        argv = [str(CLI), "--catalog", str(self.catalog), "fetch", "model",
                "--target-root-override", f"models={self.target}"]
        for headers, body, error in [
            ({"Content-Length": "8"}, b"short", "truncated download"),
            ({"Content-Length": "9"}, b"", "exceeds size limit"),
            ({}, b"123456789", "exceeds size limit"),
        ]:
            response = io.BytesIO(body)
            response.headers = headers
            with patch.object(sys, "argv", argv), patch("urllib.request.build_opener") as opener:
                opener.return_value.open.return_value = response
                with self.assertRaisesRegex(ValueError, error):
                    main()

    def test_watch(self):
        part = self.file.with_name("model.gguf.part")
        self.file.rename(part)
        partial = self.root / "model.gguf.crdownload"
        partial.write_bytes(self.data)
        self.watch(True)
        self.file.write_bytes(self.data)
        self.watch(True)
        partial.rename(self.root / "partial")
        self.watch(True)
        part.rename(self.root / "previous")
        self.file.write_bytes(b"GGUFbad")
        self.watch(True)
        self.assertTrue(self.file.exists())
        self.file.write_bytes(self.data)
        self.watch()
        self.assertFalse(self.file.exists())
        self.assertEqual((self.target / "sub/model.gguf").read_bytes(), self.data)

    def test_escape(self):
        self.target.mkdir()
        (self.target / "sub").symlink_to(self.root)
        for path in ("../escape.gguf", "/etc/passwd", "sub/model.gguf"):
            self.entry.update(target_subpath=path)
            self.save()
            self.watch(True)
            self.assertEqual(self.file.read_bytes(), self.data)

    def test_fetch(self):
        self.entry.update(auth_mode="public", source_url=self.file.as_uri())
        self.save()
        args = ("fetch", "model", "--target-root-override", f"models={self.target}")
        self.cli(*args, fail=True)
        self.cli(*args, "--allow-file-url")
        self.assertEqual((self.target / "sub/model.gguf").read_bytes(), self.data)

    def test_command(self):
        self.assertIn(
            "acquire",
            subprocess.check_output(
                ["bash", CLI.with_name("ouros"), "--list"], text=True
            ),
        )


if __name__ == "__main__":
    unittest.main()

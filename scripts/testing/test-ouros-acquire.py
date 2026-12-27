import hashlib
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
        self.cli(
            "fetch",
            "model",
            "--no-open",
            "--downloads-dir",
            str(self.root),
            "--target-root-override",
            f"models={self.target}",
            "--timeout",
            "0.15",
            "--poll-interval",
            "0.01",
            fail=fail,
        )

    def test_watch(self):
        self.file.rename(self.root / "model.gguf.part")
        (self.root / "model.gguf.crdownload").write_bytes(self.data)
        self.watch(True)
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

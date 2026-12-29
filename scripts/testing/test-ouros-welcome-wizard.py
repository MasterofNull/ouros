#!/usr/bin/env python3
"""Exercise the offline Ouros welcome CLI and atomic preferences."""
import json
import os
import runpy
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

CLI = Path(__file__).resolve().parents[1] / "system/ouros-welcome"
WIZARD = runpy.run_path(str(CLI))


class Welcome(unittest.TestCase):
    def read_cli(self, *args: str) -> dict:
        return json.loads(subprocess.check_output([str(CLI), *args, "--json"]))

    def test_detect(self) -> None:
        data = self.read_cli("--detect")
        self.assertEqual(data["modes"], ["starter", "creator", "operator"])
        self.assertIn("gpu_vendor", data)
        self.assertIn("vram_gb", data)
        self.assertIn("cpu_cores", data)
        self.assertIn("ram_gb", data)
        self.assertIn(data["recommended_gpu_layers"], range(13))

    def test_models(self) -> None:
        for gb, tier in [(8, "3B-Q4"), (16, "7B-Q4"), (32, "14B-Q4")]:
            self.assertEqual(WIZARD["model"](gb), tier)

    def test_render(self) -> None:
        for mode in ("starter", "creator", "operator"):
            data = self.read_cli("--render", "--mode", mode)
            self.assertEqual(data["selected_mode"], mode)
            self.assertTrue(data["local_health"])
            self.assertTrue(data["hardware_tier"])

    def test_nested_config(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "config" / "welcome.json"
            subprocess.check_call([str(CLI), "--write-config", str(path), "--mode", "starter"])
            self.assertEqual(json.loads(path.read_text())["selected_mode"], "starter")

    def test_config(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prefs.json"
            path.write_text("old")
            with patch.object(os, "replace", side_effect=OSError), self.assertRaises(OSError):
                WIZARD["write_config"](path, "starter", WIZARD["detect"]())
            self.assertEqual(path.read_text(), "old")
            subprocess.check_call([str(CLI), "--write-config", str(path), "--mode", "creator"])
            data = json.loads(path.read_text())
            self.assertEqual(set(data), {"schema_version", "selected_mode", "completed_at",
                                         "recommended_model", "recommended_gpu_layers"})
            self.assertEqual(data["schema_version"], 1)
            self.assertEqual(data["selected_mode"], "creator")
            self.assertIsNotNone(datetime.fromisoformat(data["completed_at"]).tzinfo)
            self.assertIsInstance(data["recommended_model"], str)
            self.assertIn(data["recommended_gpu_layers"], range(13))


if __name__ == "__main__":
    unittest.main()

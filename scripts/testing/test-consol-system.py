#!/usr/bin/env python3
"""Verify consolidated system commands and compatibility entry points."""
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

SYSTEM = Path(__file__).resolve().parents[1] / "system"


class SystemCommands(unittest.TestCase):
    def test_commands(self):
        commands = subprocess.check_output([SYSTEM / "ouros", "--list"], text=True).split()
        for name in ("battery-mode", "firmware", "maint-brief"):
            with self.subTest(name=name):
                self.assertIn(name, commands)
                canonical = SYSTEM / f"ouros-{name}"
                shim = SYSTEM / f"aq-{name}"
                for path in (canonical, shim):
                    self.assertTrue(path.is_file() and os.access(path, os.X_OK))
                    compile(path.read_bytes(), str(path), "exec")
                with patch("runpy.run_path") as run:
                    exec(shim.read_bytes(), {"__file__": str(shim)})
                    run.assert_called_once_with(str(canonical), run_name="__main__")


if __name__ == "__main__":
    unittest.main()

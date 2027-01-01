#!/usr/bin/env python3
"""Test the live oracle and disaster recovery drill."""

import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import ModuleType


class TestingCommands(unittest.TestCase):
    def test_legacy_imports(self):
        for name, entry in (("live-oracle", "main"), ("dr-drill", "run_drill")):
            path = Path(__file__).with_name("aq-" + name)
            loader = SourceFileLoader(name, str(path))
            module = ModuleType(name)
            module.__file__ = str(path)
            loader.exec_module(module)
            self.assertTrue(callable(getattr(module, entry)))
            self.assertEqual(Path(module.__file__).name, "ouros-" + name)


if __name__ == "__main__":
    unittest.main()

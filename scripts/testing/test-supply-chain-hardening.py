#!/usr/bin/env python3
"""Verify supply chain hardening settings."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class SupplyChain(unittest.TestCase):
    def test_nix_supply_chain_settings(self):
        source = (ROOT / "nix/modules/core/base.nix").read_text()
        settings = re.search(r"(?ms)^([ \t]*)nix\.settings = \{(.*?)^\1\};", source)
        self.assertIsNotNone(settings)
        assert settings is not None
        for setting in (
            "sandbox = lib.mkForce true;",
            "sandbox-fallback = lib.mkForce false;",
            "require-sigs = lib.mkForce true;",
        ):
            with self.subTest(setting=setting):
                self.assertIn(setting, map(str.strip, settings[2].splitlines()))

    def test_github_actions_sha_pinned(self):
        workflows = list((ROOT / ".github/workflows").glob("*.y*ml"))
        self.assertGreater(len(workflows), 0)
        for workflow in workflows:
            for number, line in enumerate(workflow.read_text().splitlines(), 1):
                match = re.match(r"""^\s*(?:-\s*)?uses:\s*['"]?([^\s'"#]+)""", line)
                if match and not match[1].startswith("./") and "/" in match[1]:
                    self.assertRegex(match[1].partition("@")[2], r"^[0-9a-f]{40}$",
                                     f"{workflow.name}:{number}")


if __name__ == "__main__":
    unittest.main()

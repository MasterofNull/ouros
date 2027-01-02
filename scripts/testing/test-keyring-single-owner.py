#!/usr/bin/env python3
"""Keep GNOME keyring ownership with the NixOS desktop role."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class KeyringOwnershipTest(unittest.TestCase):
    def test_desktop_enables_keyring(self) -> None:
        desktop = (ROOT / "nix/modules/roles/desktop.nix").read_text(encoding="utf-8")
        self.assertRegex(
            desktop, r"(?m)^\s*services\.gnome\.gnome-keyring\.enable\s*=\s*(?:lib\.mkDefault\s+)?true\s*;"
        )

    def test_home_manager_does_not_enable_keyring(self) -> None:
        home = (ROOT / "nix/home/base.nix").read_text(encoding="utf-8")
        enabled = re.search(
            r"(?m)^\s*services\.gnome-keyring\s*(?:\.\s*|=\s*\{[^}]*?)enable\s*=\s*true\s*;",
            home,
        )
        self.assertIsNone(enabled, "Home Manager enables services.gnome-keyring")


if __name__ == "__main__":
    unittest.main()

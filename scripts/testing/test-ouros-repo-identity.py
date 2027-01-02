#!/usr/bin/env python3
"""Verify canonical ouros-os/ouros repository URLs across core identity files."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD_SLUG = "MasterofNull/NixOS-Dev-Quick-Deploy"
NEW_URL = "https://github.com/ouros-os/ouros"


import unittest


def main() -> None:
    targets = {
        "flake.nix": "Ouros",
        "CITATION.cff": f'repository-code: "{NEW_URL}"',
        "docs/INSTALL.md": f"{NEW_URL}.git",
        "docs/QUICK_START.md": f"{NEW_URL}.git",
        "docs/user-guides/AQ-OS-SOTA-USER-MANUAL.md": NEW_URL,
        "docs/user-guides/quick-start.md": f"{NEW_URL}.git",
        "README.md": f"{NEW_URL}.git",
        "nix/iso/aqos-cosmic-iso.nix": f"{NEW_URL}.git",
    }
    for rel, required in targets.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "github.com/masterofnull/ouros" not in text.casefold(), (
            f"stale repository owner in {rel}"
        )
        assert OLD_SLUG not in text, f"stale repository slug {OLD_SLUG} found in {rel}"
        assert required in text, f"expected {required!r} in {rel}"
        print(f"PASS {rel}")


class RepositoryChecks(unittest.TestCase):
    def test_documents(self):
        main()


if __name__ == "__main__":
    main()

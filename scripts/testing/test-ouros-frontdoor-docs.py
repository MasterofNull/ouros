#!/usr/bin/env python3
"""Verify Ouros Wave R1 front-door README and top-level user docs branding."""

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = [
    "README.md",
    "docs/INSTALL.md",
    "docs/CLEAN-SETUP.md",
    "docs/QUICK_START.md",
    "docs/CONFIGURATION-REFERENCE.md",
]
REQUIRED_VISUALS = [
    "assets/branding/ouros/ouros-emblem-256.png",
    "assets/readme/ouros-hero-banner.svg",
    "assets/readme/ouros-architecture-map.svg",
    "assets/readme/ouros-hardware-tiers.svg",
    "assets/readme/ouros-rsi-loop.svg",
    "assets/readme/command-center-hero.png",
    "assets/readme/command-center-demo.gif",
    "assets/readme/command-center-services.png",
]
FORBIDDEN = [
    "MasterofNull/NixOS-Dev-Quick-Deploy",
    "AQ-OS",
    "aq-qa ",
    "aq-alerts",
    "aq-live-oracle",
]


def main() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "\n# Ouros\n" in readme or readme.startswith("# Ouros\n"), "README.md must contain # Ouros heading"
    for required in ("ouros status", "ouros qa 0", "ouros credits", "ouros-host-init", "COMMERCIAL-LICENSE", "CITATION.cff"):
        assert required in readme, f"README.md missing {required!r}"
    for vis in REQUIRED_VISUALS:
        assert vis in readme, f"README.md missing visual {vis!r}"
        path = ROOT / vis
        assert path.is_file(), f"missing README visual asset {vis}"
        if path.suffix == ".svg":
            ET.fromstring(path.read_text(encoding="utf-8"))  # noqa: S314 - repo-owned SVG asset

    for rel in DOCS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in FORBIDDEN:
            assert token not in text, f"stale legacy token {token!r} found in {rel}"
        print(f"PASS {rel}")


if __name__ == "__main__":
    main()

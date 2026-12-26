#!/usr/bin/env python3
"""Verify Ouros Wave R1 front-door README and top-level user docs branding."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = [
    "README.md",
    "docs/INSTALL.md",
    "docs/CLEAN-SETUP.md",
    "docs/QUICK_START.md",
    "docs/CONFIGURATION-REFERENCE.md",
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
    assert readme.startswith("# Ouros\n"), "README.md must lead with # Ouros"
    for required in ("ouros status", "ouros qa 0", "ouros credits", "ouros-host-init", "COMMERCIAL-LICENSE", "CITATION.cff"):
        assert required in readme, f"README.md missing {required!r}"

    for rel in DOCS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in FORBIDDEN:
            assert token not in text, f"stale legacy token {token!r} found in {rel}"
        print(f"PASS {rel}")


if __name__ == "__main__":
    main()

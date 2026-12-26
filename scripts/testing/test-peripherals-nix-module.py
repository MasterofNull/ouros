#!/usr/bin/env python3
"""Verify nix/modules/hardware/peripherals.nix syntax, wiring, and security posture."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "nix" / "modules" / "hardware" / "peripherals.nix"
DEFAULT_HW = ROOT / "nix" / "modules" / "hardware" / "default.nix"
PRD = ROOT / ".agent" / "PROJECT-OUROS-ACQUIRE-PRD.md"


def main() -> int:
    assert MODULE.is_file(), f"Missing {MODULE}"
    assert DEFAULT_HW.is_file(), f"Missing {DEFAULT_HW}"
    assert PRD.is_file(), f"Missing {PRD}"

    if shutil.which("nix-instantiate"):
        proc = subprocess.run(
            ["nix-instantiate", "--parse", str(MODULE)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"Nix parse failed:\n{proc.stderr}"

    default_text = DEFAULT_HW.read_text(encoding="utf-8")
    assert "./peripherals.nix" in default_text, "peripherals.nix must be imported in nix/modules/hardware/default.nix"

    text = MODULE.read_text(encoding="utf-8")
    required_snippets = [
        "services.hardware.bolt.enable = lib.mkDefault true;",
        "hardware.i2c.enable = lib.mkDefault true;",
        "services.colord.enable = lib.mkDefault true;",
        "services.pcscd.enable = lib.mkDefault true;",
        "hardware.sane = {",
        "services.avahi = {",
        "hardware.logitech.wireless.enable = lib.mkDefault true;",
        "hardware.uinput.enable = lib.mkDefault true;",
        "hardware.keyboard.qmk.enable = lib.mkDefault true;",
        "services.udisks2.enable = lib.mkDefault true;",
        "services.gvfs.enable = lib.mkDefault true;",
        'etc/udev/rules.d/70-vial-webhid.rules',
        'ATTRS{serial}=="*vial:f64c2b3c*", MODE="0600", TAG+="uaccess"',
        '"bluez5.enable-sbc-xq" = true;',
    ]
    for snippet in required_snippets:
        assert snippet in text, f"Missing expected declaration in peripherals.nix: {snippet}"

    # Multi-user security invariant: never widen hidraw to GROUP="users"
    assert 'GROUP="users"' not in text, "peripherals.nix must not grant GROUP=users on hidraw devices"

    prd_text = PRD.read_text(encoding="utf-8")
    assert "Zero Static Token Storage" in prd_text
    assert "ouros://acquire" in prd_text

    print("PASS: peripherals.nix and PROJECT-OUROS-ACQUIRE-PRD.md verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Verify the four promoted Ouros operations commands and their CLI registration."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
nix = (root / "nix/modules/core/ouros-cli.nix").read_text()
for directory, name in [
    ("ai", "skill-audit"),
    ("ai", "alert-to-drop"),
    ("ai", "notify-rsi-watch"),
    ("data", "qdrant-optimize"),
]:
    folder = root / "scripts" / directory
    legacy = folder / f"aq-{name}"
    canonical = folder / f"ouros-{name}"
    assert legacy.read_text().splitlines()[1] == "# aq-shim"
    assert f'      ln -sf {canonical.name} "$out/bin/{legacy.name}"' in nix
    assert f'      install -m 0755 ${{../../../scripts/{directory}/{canonical.name}}} "$out/bin/{canonical.name}"' in nix
    def help_text(path):
        return subprocess.check_output([sys.executable, path, "--help"])

    assert help_text(legacy) == help_text(canonical)
    subprocess.run([sys.executable, "-c", """
from importlib.machinery import SourceFileLoader
import sys
module = SourceFileLoader("compat", sys.argv[1]).load_module()
assert callable(module.main)
""", legacy], check=True)
    print(f"PASS {name}")

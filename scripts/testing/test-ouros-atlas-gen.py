#!/usr/bin/env python3
"""Regression tests for deterministic SYSTEM-ATLAS generation and freshness gate."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
gate = Path("scripts/governance/tier0.d/check-system-atlas.sh")
generator = Path("scripts/governance/ouros-atlas-gen")
atlas = Path("docs/architecture/SYSTEM-ATLAS.md")

subprocess.run([sys.executable, root / generator, "--self-test"], check=True)
with tempfile.TemporaryDirectory() as directory:
    fixture = Path(directory)
    for path in (gate, generator, atlas, Path("flake.lock"),
                 Path("config/activation-manifest.json"), Path("nix/modules/core/options.nix")):
        (fixture / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / path, fixture / path)
    subprocess.run(["bash", gate], cwd=fixture, check=True)
    with (fixture / atlas).open("a") as output:
        output.write("stale")
    if subprocess.run(["bash", gate], cwd=fixture).returncode != 1:
        raise SystemExit("Expected stale atlas rejection")
print("Atlas self-test and freshness mutation passed")

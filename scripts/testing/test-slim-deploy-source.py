#!/usr/bin/env python3
"""Exercise the filtered source with a temporary repository."""
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "nix/lib/slim-source.nix"
EXCLUDED = [
    "archive/item", "docs/archive/item", ".agent/archive/item",
    ".agents/archive/item", ".agents/delegation/item", ".reports/item",
    ".understand-anything/knowledge-graph.json", ".git/index",
]
KEPT = [
    "scripts/run", "config/settings", "formal/proof", "templates/page",
    "nix/modules/core.nix", "docs/guide", "scripts/archive/run",
]


def main():
    source = HELPER.read_text()
    assert "lib.cleanSourceWith" in source
    for path in EXCLUDED:
        name = path if path.endswith(".json") else str(Path(path).parent)
        assert f'"{name}"' in source
    caller = (ROOT / "nix/modules/core/ouros-cli.nix").read_text()
    assert "scripts = import ../../lib/slim-source.nix lib ../../../scripts;" in caller
    assert "${scripts}/governance/ouros-preflight" in caller
    print("Static filter and CLI caller checks passed")
    if not shutil.which("nix"):
        print("Nix unavailable, evaluation skipped")
        return
    with TemporaryDirectory() as directory:
        for name in EXCLUDED + KEPT:
            path = Path(directory) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        expr = f"""
          let
            lib = import <nixpkgs/lib>;
            src = import {HELPER} lib {directory};
          in map (name: builtins.pathExists "${{src}}/${{name}}")
            (builtins.fromJSON ''{json.dumps(EXCLUDED + KEPT)}'')
        """
        result = subprocess.check_output(
            ["nix", "eval", "--impure", "--json", "--expr", expr], text=True
        )
        assert json.loads(result) == [False] * len(EXCLUDED) + [True] * len(KEPT)
        print("Nix evaluation passed for 8 exclusions and 7 retained paths")


if __name__ == "__main__":
    main()

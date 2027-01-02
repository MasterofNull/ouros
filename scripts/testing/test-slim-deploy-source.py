#!/usr/bin/env python3
"""Exercise the filtered source with a temporary repository."""
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
ISO = ROOT / "nix/iso/aqos-cosmic-iso.nix"
EXCLUDED = [
    ".agent/a", ".agents/plans/b", "node_modules/c", "archive/d", "docs/archive/e",
    "archive/item", "docs/archive/item", ".agent/archive/item",
    ".agents/archive/item", ".agents/delegation/item", ".reports/item",
    ".understand-anything/knowledge-graph.json", ".git/index",
]
KEPT = [
    "scripts/f", "nix/g", "config/h",
    "scripts/run", "config/settings", "formal/proof", "templates/page",
    "nix/modules/core.nix", "docs/guide", "scripts/archive/run",
]


def main():
    count = size = 0
    for archive in ("archive", "docs/archive", ".agent/archive", ".agents/archive"):
        for path in (ROOT / archive).rglob("*"):
            if not path.is_symlink() and path.is_file():
                count += 1
                size += path.stat().st_size
    print(f"Excluded archives: {count} files, {size} bytes")

    with TemporaryDirectory() as directory:
        for name in EXCLUDED + KEPT:
            path = Path(directory) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        expr = f"""
          let
            lib = import <nixpkgs/lib>;
            module = import {ISO} {{inherit lib; aqosRepoSrc = {directory}; pkgs = {{}}; modulesPath = ./.;}};
            src = module.environment.etc."aqos-repo".content.source;
          in map (name: builtins.pathExists "${{src}}/${{name}}")
            (builtins.fromJSON ''{json.dumps(EXCLUDED + KEPT)}'')
        """
        result = subprocess.check_output(
            ["nix", "eval", "--impure", "--json", "--expr", expr], text=True
        )
        assert json.loads(result) == [False] * len(EXCLUDED) + [True] * len(KEPT)
        print("Nix evaluation passed for 13 exclusions and 10 retained paths")


if __name__ == "__main__":
    main()

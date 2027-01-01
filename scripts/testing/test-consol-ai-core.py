#!/usr/bin/env python3
"""Check canonical CLI syntax and compatibility dispatch."""
import os
import subprocess
from pathlib import Path

AI = Path(__file__).resolve().parents[1] / "ai"

for name in ("qa", "hints", "prime", "resume"):
    target = AI / f"ouros-{name}"
    shim = AI / f"aq-{name}"
    for path in (target, shim):
        assert path.is_file() and os.access(path, os.X_OK), path
        if name == "qa":
            subprocess.run(["bash", "-n", path], check=True)
        else:
            compile(path.read_bytes(), str(path), "exec")
    source = shim.read_text()
    if name == "qa":
        assert f'/ouros-{name}" "$@"' in source and "exec bash " in source
        subprocess.run(["bash", str(shim), "--help"], check=True, stdout=subprocess.DEVNULL)
    else:
        assert f'runpy.run_path(str(Path(__file__).with_name("ouros-{name}")), run_name="__main__")' in source

print("PASS: four canonical CLIs and compatibility shims")

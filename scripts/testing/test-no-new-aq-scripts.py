#!/usr/bin/env python3
"""Exercise the namespace gate on the repository and isolated additions."""
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = Path("scripts/governance/ouros-namespace-audit")


def main():
    for flag in ("--self-test", "--check"):
        subprocess.run(["python3", AUDIT, flag], cwd=ROOT, check=True)
    subprocess.run(["bash", "scripts/governance/tier0.d/check-no-new-aq-scripts.sh"],
                   cwd=ROOT, check=True)
    for fixture in ("scripts/aq-fake-sprawl", "nix/modules/test.nix"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / AUDIT).parent.mkdir(parents=True)
            (root / "config").mkdir()
            shutil.copy(ROOT / AUDIT, root / AUDIT)
            subprocess.run(["python3", AUDIT, "--write-baseline"], cwd=root, check=True)
            cache = root / "scripts/ai/__pycache__/aq-fake.cpython-314.pyc"
            cache.parent.mkdir(parents=True)
            cache.touch()
            subprocess.run(["python3", AUDIT, "--check"], cwd=root, check=True)
            target = root / fixture
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("systemd.services.aq-fake-sprawl = {};" if target.suffix else "")
            result = subprocess.run(["python3", AUDIT, "--check"], cwd=root, capture_output=True)
            if result.returncode != 1 or b"aq-fake-sprawl" not in result.stdout:
                raise SystemExit(f"Expected rejection of {fixture}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Exercise the offline starter CLI in temporary projects."""
import json
import subprocess
import tempfile
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "system/ouros-starter"


def run(*args: str, fail: bool = False) -> str:
    result = subprocess.run([str(CLI), *args], check=False, capture_output=True, text=True)
    assert (result.returncode != 0) == fail, result.stderr
    return result.stdout


def main() -> None:
    catalog = json.loads(run("list", "--json"))
    assert {item["pack"] for item in catalog} == {"web", "game", "python-rust", "embedded", "ai-lab"}
    listing = run("list")
    with tempfile.TemporaryDirectory() as directory:
        for item in catalog:
            pack = item["pack"]
            assert pack in listing and item["prompt"] and item["description"]
            root = Path(directory) / pack
            run("init", pack, str(root), "--git-checkpoint")
            assert all((root / name).is_file() for name in item["files"])
            run("validate", str(root))
            assert subprocess.check_output(["git", "rev-list", "--count", "HEAD"], cwd=root).strip() == b"1"
            run("init", pack, str(root), fail=True)
            (root / "README.md").write_text("")
            run("validate", str(root), fail=True)
            print(f"PASS {pack}")
        run("init", "web", directory + "/../escape", fail=True)


if __name__ == "__main__":
    main()

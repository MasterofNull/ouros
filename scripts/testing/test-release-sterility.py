#!/usr/bin/env python3
"""Exercise release sterility checks against isolated fixtures."""

import json
import subprocess
import tempfile
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "governance/check-release-sterility.sh"


def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        empty = subprocess.run(
            [GATE, "--target-dir", root, "--json"], check=False, capture_output=True, text=True
        )
        assert empty.returncode == 1
        assert json.loads(empty.stdout)["status"] == "FAIL"

        target = root / "scripts/system/ouros-test"
        target.parent.mkdir(parents=True)
        for content, expected in (
            ("clean", "PASS"),
            ("disk-encryption", "PASS"),
            ("sk-" + "example", "FAIL"),
            ("AKIA" + "example", "FAIL"),
            ("hyp" + "erd", "FAIL"),
            ("Documents/NixOS-" + "Dev-Quick-Deploy", "FAIL"),
            ("hyp" + "erd # sterility-ok", "PASS"),
            ("ghp_" + "example # sterility-ok", "FAIL"),
        ):
            target.write_text(content)
            result = subprocess.run(
                [GATE, "--target-dir", root, "--json"], check=False, capture_output=True, text=True
            )
            assert result.returncode == int(expected == "FAIL"), result
            assert json.loads(result.stdout)["status"] == expected
            label = content.replace("hyp" + "erd", "username")
            print(expected, "legacy repository path" if content.startswith("Documents/") else label)


def load_tests(loader, tests, pattern):
    import unittest

    tests.addTest(unittest.FunctionTestCase(main))
    return tests


if __name__ == "__main__":
    main()

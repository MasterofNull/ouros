#!/usr/bin/env python3
"""Verify ouros-release-attest SBOM, sterility, and installed /tmp execution."""

import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch


class ContractTest(unittest.TestCase):
    def test_failure_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("flake.nix", "flake.lock", "config/ouros-grade-floor.json", "config/ci-checks.json"):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text('{"nodes": {}}')
            grade = root / "scripts/system/ouros-grade"
            grade.parent.mkdir(parents=True)
            grade.write_text("import sys, json\nprint(json.dumps(dict(args=sys.argv[1:])))\nsys.exit(7)")
            check = root / "scripts/governance/check-release-sterility.sh"
            check.parent.mkdir()
            check.write_text("""echo '{"status":"PASS"}'""")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            output = root / "bundle.json"
            script = Path(__file__).resolve().parents[1] / "system/ouros-release-attest"
            result = subprocess.run([sys.executable, script, "--repo-root", root, "--out", output], check=False)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(output.read_text())["grade"],
                             {"args": ["--repo-root", tmp, "--json"], "returncode": 7})

    def test_contract(self):
        root = Path(__file__).resolve().parents[2]

        output = subprocess.check_output(
            [root / "scripts/system/ouros-release-attest", "--skip-grade"], cwd=root
        )
        bundle = json.loads(output)
        tmp = tempfile.gettempdir()
        with tempfile.TemporaryDirectory(dir=tmp) as directory:
            installed = Path(directory) / "bin/ouros-release-attest"
            installed.parent.mkdir()
            shutil.copy2(root / "scripts/system/ouros-release-attest", installed)
            copied = subprocess.check_output(
                [installed, "--skip-grade"],
                cwd=tmp,
                env={**os.environ, "OUROS_REPO_ROOT": str(root)},
            )
            assert json.loads(copied)["artifacts"] == bundle["artifacts"]
        assert bundle["schema_version"] == "1.0"
        run: Any = runpy.run_path(str(root / "scripts/system/ouros-release-attest"))[
            "run"
        ]
        failed = subprocess.CompletedProcess([], 1, '{"score": 42}', "")
        with patch("subprocess.run", return_value=failed):
            assert run(root, "ouros-grade", "--json") == {"score": 42, "returncode": 1}

        assert bundle["sterility"]["status"] == "PASS"
        assert bundle["grade"] == {"skipped": True}
        for name in (
            "flake.nix",
            "flake.lock",
            "config/ouros-grade-floor.json",
            "config/ci-checks.json",
        ):
            assert (
                bundle["artifacts"][name]
                == hashlib.sha256((root / name).read_bytes()).hexdigest()
            )
        sbom = bundle["sbom"]
        assert (sbom["bomFormat"], sbom["specVersion"], sbom["version"]) == (
            "CycloneDX",
            "1.5",
            1,
        )
        assert len(sbom["components"]) >= 5
        names = []
        for component in sbom["components"]:
            assert component["type"] == "library" and component["version"]
            assert component["purl"].startswith("pkg:")
            names.append(component["name"])
        assert names == sorted(names)
        assert b"/home/" not in output and b"hyper" + b"d" not in output.lower()


if __name__ == "__main__":
    unittest.main()

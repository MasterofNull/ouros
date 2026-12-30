#!/usr/bin/env python3
"""Check standalone and public Ouros UTCP discovery against the dashboard."""

import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dashboard/backend"))
from api.main import app


class ContractTest(unittest.TestCase):
    def test_package(self):
        nix = (ROOT / "nix/modules/core/ouros-cli.nix").read_text()
        route = "dashboard/backend/api/routes/utcp.py"
        self.assertIn('install -Dm644 ${../../../' + route + '} "$out/' + route + '"', nix)
        self.assertIn('install -Dm755 ${../../../scripts/system/ouros-utcp-export} "$out/libexec/ouros-utcp-export"', nix)
        self.assertIn('exec ${pkgs.python3}/bin/python3 "$out/libexec/ouros-utcp-export"', nix)
        self.assertIn("exec ${pkgs.python3}/bin/python3 ${../../../scripts/system/ouros-release-attest}", nix)

    def test_contract(self):

        system = ROOT / "scripts/system"
        attest = runpy.run_path(str(system / "ouros-release-attest"))
        failure = attest["run"](
            ROOT, sys.executable, "-c", "raise SystemExit(7)", "--json"
        )
        assert failure == {"status": "FAIL", "returncode": 7, "stderr": ""}
        exporter = ROOT / "scripts/system/ouros-utcp-export"
        sentinel = "private-test-value"
        env = dict(os.environ, API_TOKEN=sentinel, SERVICE_HOST="private.example")
        output = subprocess.check_output([exporter], env=env, text=True)
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "libexec" / exporter.name
            route = Path(directory) / "dashboard/backend/api/routes/utcp.py"
            for target, source in (
                (installed, exporter),
                (route, ROOT / route.relative_to(directory)),
            ):
                target.parent.mkdir(parents=True)
                shutil.copy2(source, target)
            env["OUROS_REPO_ROOT"] = tempfile.gettempdir()
            assert subprocess.check_output([installed], env=env, text=True) == output
        assert sentinel not in output and "private.example" not in output
        manual = json.loads(output)
        assert manual["manual_version"] == "1.0.0"
        assert manual["utcp_version"] == "1.1.0"
        assert manual["name"] == "ouros-ai-dev"
        for tool in manual["tools"]:
            assert tool["inputs"] == {
                "type": "object",
                "properties": {},
                "required": [],
            }
            assert "call_template" not in tool
        templates = [tool["tool_call_template"] for tool in manual["tools"]]
        assert {t["call_template_type"] for t in templates} == {"http", "cli"}
        assert any(t.get("url", "").endswith("/api/grade") for t in templates)
        expected = {
            "ouros.cli.release.attest": "ouros-release-attest",
            "ouros.cli.grade": "ouros-grade --json",
            "ouros.cli.alerts": "ouros-alerts",
            "ouros.cli.vm.verify": "scripts/system/ouros-vm verify --dry-run --include-host-tests",
            "ouros.cli.sterility": "scripts/governance/check-release-sterility.sh --json",
        }
        cli = {}
        for tool in manual["tools"]:
            assert tool["description"] and tool["tags"]
            template = tool["tool_call_template"]
            if template["call_template_type"] == "cli":
                assert template["env_vars"] == {}
                commands = template["commands"]
                assert isinstance(commands, list) and len(commands) == 1
                assert commands[0]["append_to_final_output"] is True
                cli[tool["name"]] = commands[0]["command"]
        assert cli == expected

        response = TestClient(app).get(
            "/.well-known/utcp.json", headers={"Host": "private.example"}
        )
        assert response.status_code == 200, response.text
        assert response.json() == manual
        print("UTCP exporter and dashboard passed")


if __name__ == "__main__":
    unittest.main()

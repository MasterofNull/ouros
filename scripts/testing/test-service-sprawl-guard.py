#!/usr/bin/env python3
"""Exercise the service topology budget against the checkout and a fixture."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "scripts/governance/ouros-service-audit"


def audit(*args, cwd=ROOT, status=0):
    result = subprocess.run([sys.executable, AUDIT, *args], cwd=cwd, capture_output=True, text=True)
    if result.returncode != status:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


class SprawlGuard(unittest.TestCase):
    def test_live_budget(self):
        print(audit("--check").strip())

    def test_self_test(self):
        print(audit("--self-test").strip())

    def test_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            module = root / "nix/modules/nested/test.nix"
            module.parent.mkdir(parents=True)
            module.write_text("""{
              systemd.services.foo = {};
              systemd.paths.foo = {};
              systemd.timers.foo.timerConfig.OnUnitActiveSec = "4min";
              systemd.timers.bar.timerConfig.OnCalendar = "minutely";
            }""")
            audit("--write-baseline", cwd=root)
            audit("--check", cwd=root)
            module.write_text(module.read_text().replace("{}", "{ systemd.services.foo-sprawl = {}; }", 1))
            failure = audit("--check", cwd=root, status=1)
            self.assertIn("unbudgeted foo-sprawl.service", failure)
            findings = json.loads(audit("--report", "--json", cwd=root))["findings"]
            self.assertEqual(findings["polling"], ["bar.timer", "foo.timer"])
            self.assertEqual(findings["relay"], ["foo.path"])
            self.assertEqual(findings["overlap"], ["foo-sprawl.service", "foo.service"])
            self.assertEqual(findings["unbudgeted"], ["foo-sprawl.service"])
            budget = root / "config/service-topology-budget.json"
            data = json.loads(budget.read_text())
            data["max_units"] += 1
            data["units"]["foo-sprawl.service"] = {
                "domain": "foo", "trust_boundary": "shared", "grandfathered": False,
            }
            data["units"]["foo.service"]["trust_boundary"] = "shared"
            budget.write_text(json.dumps(data))
            self.assertIn("overlapping trust boundary", audit("--check", cwd=root, status=1))
            data["units"]["foo-sprawl.service"]["trust_boundary"] = "isolated"
            budget.write_text(json.dumps(data))
            audit("--check", cwd=root)

    def test_user_units(self):
        from runpy import run_path

        scan = run_path(str(Path(__file__).resolve().parents[1] / "governance" / "ouros-service-audit"))["scan"]
        for kind, suffix in (("services", "service"), ("timers", "timer"), ("paths", "path")):
            self.assertEqual(list(scan(f"systemd.user.{kind}.x = {{}};")), [(f"x.{suffix}", {})])

    def test_tier0_gate_script_runs(self) -> None:
        gate = Path(__file__).resolve().parents[1] / "governance" / "tier0.d" / "check-service-sprawl-guard.sh"
        res = subprocess.run(["bash", str(gate)], capture_output=True, text=True, check=False)
        assert res.returncode == 0, res.stdout + res.stderr


if __name__ == "__main__":
    unittest.main()

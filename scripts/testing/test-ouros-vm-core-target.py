#!/usr/bin/env python3
"""Purpose: Verify slim headless ouros-vm-core target and vm-clean activating unit skip."""
import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[2]
TARGET = "ouros-vm-core"


class CoreTargetTest(unittest.TestCase):
    def test_vm_clean_optional_ai_unit(self):
        script = ROOT / "scripts/health/system-health-check.sh"
        subprocess.run(["bash", "-n", script], check=True)
        function = script.read_text().split("check_unit() {", 1)[1].split("\n}", 1)[0]
        for state, substate, restarts, code in (
            ("inactive", "dead", "0", 0),
            ("activating", "start-pre", "0", 0),
            ("activating", "auto-restart", "1", 1),
            ("failed", "failed", "0", 1),
        ):
            with self.subTest(state=state, substate=substate):
                result = subprocess.run(["bash", "-c", """
                    profile=vm-clean
                    fail=0
                    unit_state=$1
                    substate=$2
                    restarts=$3
                    declare -A skipped
                    systemctl() {
                        case "$3" in
                            LoadState) echo loaded ;;
                            ActiveState) echo "$unit_state" ;;
                            SubState) echo "$substate" ;;
                            NRestarts) echo "$restarts" ;;
                            *) return 1 ;;
                        esac
                    }
                    check_unit() {
                """ + function + """
                    }
                    check_unit ai-aidb.service
                    exit "$fail"
                """, "bash", state, substate, restarts], capture_output=True, text=True)
                self.assertEqual(result.returncode, code, result.stderr)
                expected = "FAIL" if code else "SKIP"
                self.assertTrue(result.stdout.startswith(expected + " ai-aidb.service "))

    def test_roles(self):
        flake = (ROOT / "flake.nix").read_text()
        declaration = flake.split(f"{TARGET} = mkHost {{", 1)[1].split("};", 1)[0]
        for role in ("desktop", "gaming", "virtualization"):
            self.assertIn(f"mySystem.roles.{role}.enable = lib.mkForce false;", declaration)

    def test_dry_run(self):
        output = subprocess.check_output(
            ["scripts/system/ouros-vm", "verify", "--target", TARGET, "--dry-run", "--json"],
            cwd=ROOT,
        )
        self.assertIn(f".#nixosConfigurations.{TARGET}.config.system.build.vm",
                      json.dumps(json.loads(output)))

    def test_parse(self):
        subprocess.run(["nix-instantiate", "--parse", "flake.nix"],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Exercise DP3 catalog validation and offline confinement checks."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class Hardening(unittest.TestCase):
    def test_catalog(self) -> None:
        subprocess.run(["scripts/ai/aq-factory", "validate-pack", "--repo", "."], check=True)
        entries = json.loads(Path("factory/packs/packs-catalog.json").read_text())["packs"]
        self.assertIn("dp3-kernel-os-hardening",
                      [entry["pack_id"] for entry in entries if entry["status"] == "planned"])

    def test_confinement(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            unit = Path(directory, "unit")
            profile = Path(directory, "profile")
            unit.write_text("[Service]\nPrivateTmp=true\nProtectSystem=strict\nProtectHome=read-only\n")
            for mode, violation in [("ix", "NoNewPrivileges"), ("ix", ""), ("ux", "ux"), ("ux /bin/sh", "ux"), ("Ux /bin/bash", "Ux")]:
                if not violation:
                    unit.write_text(unit.read_text() + "NoNewPrivileges=true\n")
                rule = mode if " " in mode else f"/bin/tool {mode}"
                profile.write_text(f"profile sample {{ {rule}, }}")
                self.check_profile(unit, profile, violation)
            for declaration in ("flags=(complain) { /bin/tool ix, }", "{ file, }", "{ capability, }"):
                profile.write_text("profile sample " + declaration)
                self.check_profile(unit, profile, "AppArmor")

    def check_profile(self, unit: Path, profile: Path, violation: str) -> None:
        result = subprocess.run(["scripts/security/ouros-confinement-profile-check",
                                         "--unit-file", unit, "--apparmor", profile, "--json"],
                                        check=False, capture_output=True, text=True)
        self.assertEqual(result.returncode, int(bool(violation)), result.stderr)
        errors = json.loads(result.stdout)["violations"]
        if violation:
            self.assertIn(violation, str(errors))
        else:
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()

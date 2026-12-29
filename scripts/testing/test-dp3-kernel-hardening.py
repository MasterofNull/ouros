#!/usr/bin/env python3
"""Exercise DP3 catalog validation and offline confinement checks."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Hardening(unittest.TestCase):
    def test_catalog(self) -> None:
        entries = json.loads((ROOT / "factory/packs/packs-catalog.json").read_text())["packs"]
        matches = [entry for entry in entries if entry["pack_id"] == "dp3-kernel-os-hardening"]
        self.assertEqual(len(matches), 1)
        entry = matches[0]
        self.assertEqual(entry["status"], "planned")
        self.assertEqual(entry["manifest"], "factory/packs/dp3-kernel-os-hardening.json")
        manifest = json.loads((ROOT / entry["manifest"]).read_text())
        contract = json.loads((ROOT / "contracts/factory-domain-pack-v1.json").read_text())
        self.assertFalse(set(contract["required"]) - manifest.keys())
        if not contract["additionalProperties"]:
            self.assertFalse(manifest.keys() - contract["properties"].keys())
        self.assertEqual(manifest["pack_id"], entry["pack_id"])
        self.assertEqual(manifest["status"], "planned")
        self.assertEqual(manifest["prerequisites"], entry["prerequisites"])
        for path in [manifest["entry_manifest"], manifest["parity_test"], *manifest["layers"]]:
            target = (ROOT / path).resolve()
            self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), path)

    def test_confinement(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            unit = Path(directory, "unit")
            profile = Path(directory, "profile")
            unit.write_text("[Service]\nPrivateTmp=true\nProtectSystem=strict\nProtectHome=read-only\n")
            for mode, violation in [("ix", "NoNewPrivileges"), ("ix", ""), ("ux", "AppArmor"), ("ux /bin/sh", "AppArmor"), ("Ux /bin/bash", "AppArmor")]:
                if not violation:
                    unit.write_text(unit.read_text() + "NoNewPrivileges=true\n")
                rule = mode if " " in mode else f"/bin/tool {mode}"
                profile.write_text(f"profile sample {{ {rule}, }}")
                self.check_profile(unit, profile, violation)
            for rule in ("@{PROC}/1/status r", "/var/lib/nix r", "deny /bin/sh x"):
                profile.write_text(f"profile s {{ {rule}, }}")
                self.check_profile(unit, profile, "")
            for probe in (
                "profile s {\n /tmp/a#b r, /usr/bin/bash ux,\n}",
                "profile s {\n /tmp/a#b r, capability,\n}",
                "profile s { priority=1 capability, }",
                "profile s { ptrace (trace), }",
                "profile s { signal (send), }",
                "profile s { network unix, }",
                "profile s { unix (send, receive), }",
                "profile s { profile c { /bin/sh ux, } }",
                "profile s { ^h { /bin/sh ux, } }",
                "profile s { @{HOME}/{,**} rw, }",
                "profile s { @{ROOT}/** rw, }",
                "profile s { /{*,x}/* rw, }",
                "profile s { link, }",
                "profile s { all, }",
                "profile s flags=(enforce) { allow all, }",
                "profile s (complain) { /bin/a ix, }",
                "profile s flags=(default_allow) { }",
                'profile s { file /** rwlk, }',
                'profile s { allow file /** rw, }',
                'profile s { /{,**} rwlk, }',
                'profile s { rw /**, }',
                'profile s { /**/* rw, }',
                'profile s { "/tmp/a#b" r, /usr/bin/bash ux, }',
                "profile s { /** rwlk, }",
                "profile s { /** ix, }",
                "profile s { network, }",
                "profile s { mount, }",
                "profile s { /?** rwlk, }",
                "profile s { /[a-z]** rwlk, }",
                "profile s { /[!x]** rwlk, }",
                "profile s { /{,?}** rwlk, }",
                "profile s { /{usr,etc,var,home}/** rwlk, }",
                "profile s { umount, }",
                "profile s { remount, }",
                "profile s { mqueue, }",
                "profile s { io_uring, }",
                "profile s { /**{,/} rw, }",
                "profile s { /**[^z] rw, }",
                "profile s { /[^x]** rw, }",
                "profile s { @{HOME}/** w, }",
                "profile s { userns, }",
                "profile s { pivot_root, }",
                "profile s { signal, }",
                "profile s { unix, }",
                "profile s { dbus, }",
                "profile s { mount options=(rw), }",

                "profile s { ptrace, }",
                "profile s { audit file, }",
                "profile s { owner file, }",
                "profile s { ux @{bin}/sh, }",
            ):
                profile.write_text(probe)
                self.check_profile(unit, profile, "AppArmor")
            for declaration in ("flags=(complain) { /bin/tool ix, }", "{ file, }", "{ capability, }"):
                profile.write_text("profile sample " + declaration)
                self.check_profile(unit, profile, "AppArmor")

    def check_profile(self, unit: Path, profile: Path, violation: str) -> None:
        result = subprocess.run([str(ROOT / "scripts/security/ouros-confinement-profile-check"),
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

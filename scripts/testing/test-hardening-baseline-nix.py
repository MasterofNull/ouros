#!/usr/bin/env python3
"""Check the security module import and hardening defaults."""

import unittest
from pathlib import Path

SECURITY = Path(__file__).resolve().parents[2] / "nix/modules/security"


class HardeningBaseline(unittest.TestCase):
    def test_import(self) -> None:
        self.assertIn("./hardening-baseline.nix", (SECURITY / "default.nix").read_text())

    def test_baseline(self) -> None:
        path = SECURITY / "hardening-baseline.nix"
        self.assertTrue(path.is_file(), "Missing hardening-baseline.nix")
        source = path.read_text()
        for name, default in (("ntsTimeSync", "true"), ("pamFaillock", "true"), ("usbguard", "false")):
            self.assertRegex(source, rf"{name}\.enable = (?:lib\.)?mkOption \{{[^}}]*default = {default};")
        for directive in (
            "servers = lib.mkForce [];",
            "enableNTS = true;",
            "minsources 2",
            "pam_faillock.so",
            '["preauth"]',
            '["authfail"]',
            '["authsucc"]',
            "deny = 5",
            "unlock_time = 600",
            'presentControllerPolicy = "allow";',
            'presentDevicePolicy = "allow";',
            'implicitPolicyTarget = "block";',
            'IPCAllowedUsers = ["root" config.mySystem.primaryUser];',
            "authselectmode require",
            "iburst nts",
            "nocerttimecheck 1",
            "services.timesyncd.enable = lib.mkForce false;",
            "security/faillock.conf",
        ):
            self.assertIn(directive, source)
        self.assertIn('args = args ++ ["conf=/etc/security/faillock.conf"]', source)
        self.assertEqual(source.count("= faillock ") + source.count("(faillock "), 4)


if __name__ == "__main__":
    unittest.main()

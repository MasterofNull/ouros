#!/usr/bin/env python3
"""Purpose: Verify security-fixes overlay avoids global Unbound cache bust and tracks Grype expiry."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = ROOT / "nix/overlays/security-fixes.nix"


class SecurityOverlayTest(unittest.TestCase):
    def test_unbound_uses_nixpkgs(self):
        overlay = OVERLAY.read_text()
        self.assertNotRegex(overlay, r'(?m)^\s*"?unbound"?\s*=')
        self.assertNotIn("unboundPatched", overlay)

    def test_unbound_exceptions(self):
        rules = re.split(r"(?m)^  - vulnerability: ", (ROOT / ".grype.yaml").read_text())
        for cve in ("CVE-2026-133557", "CVE-2026-133569"):
            with self.subTest(cve=cve):
                matches = [rule for rule in rules if rule.splitlines()[0] == cve]
                for rule in matches:
                    self.assertIn("name: unbound", rule)
                    self.assertRegex(rule, r"reason: .*\bWR-SEC-UNBOUND-1\b")
                    self.assertRegex(rule, r"reason: .*\bexpires=\d{4}-\d{2}-\d{2}\b")

    def test_overlay_parses(self):
        subprocess.run(["nix-instantiate", "--parse", OVERLAY], stdout=subprocess.DEVNULL, check=True)


if __name__ == "__main__":
    unittest.main()

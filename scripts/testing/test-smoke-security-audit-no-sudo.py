#!/usr/bin/env python3
"""Verify smoke-security-audit-compliance.sh never invokes unprivileged sudo -n."""
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("smoke-security-audit-compliance.sh")


class AuditRefreshTest(unittest.TestCase):
    def test_root_only_refresh(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertNotRegex(source, r"\bsudo\s+-n\b")
        self.assertIn(
            "[[ ${EUID:-$(id -u)} -eq 0 ]] && systemctl start ai-security-audit.service",
            source,
        )

    def test_syntax(self) -> None:
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)


if __name__ == "__main__":
    unittest.main()

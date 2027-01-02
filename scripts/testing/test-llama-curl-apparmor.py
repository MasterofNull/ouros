#!/usr/bin/env python3
"""Check curl readiness probe confinement in source and evaluated policy."""

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class CurlPolicy(unittest.TestCase):
    def check_profile(self, text):
        profile = re.search(
            r"^\s*profile ai-llama-cpp \S+/bin/llama-server flags=\(attach_disconnected\) \{"
            r"(.*?)^\s*\}",
            text, re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(profile)
        for rule in ("deny /etc/passwd r,", "deny /run/nscd/socket r,", "deny / r,", "deny /dev/tty rw,"):
            self.assertIn(rule, map(str.strip, profile.group(1).splitlines()))

    def test_source(self):
        self.check_profile((ROOT / "nix/modules/roles/ai-stack.nix").read_text())

    def test_evaluated(self):
        self.check_profile(subprocess.check_output([
            "nix", "eval", "--no-write-lock-file", "--raw",
            ".#nixosConfigurations.hyperd-ai-dev.config.security.apparmor.policies.ai-llama-cpp.profile",
        ], cwd=ROOT, text=True))


if __name__ == "__main__":
    unittest.main()

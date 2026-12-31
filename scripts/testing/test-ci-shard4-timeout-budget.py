#!/usr/bin/env python3
"""Purpose: Verify shard 4 sudo-wildcards test timeout budget in config/ci-checks.json."""
import json
import unittest
from pathlib import Path


class Shard4TimeoutBudgetTest(unittest.TestCase):
    def test_sudo_wildcards_budget(self):
        manifest = Path(__file__).resolve().parents[2] / "config/ci-checks.json"
        config = json.loads(manifest.read_text(encoding="utf-8"))
        budget = config["test_timeouts"][
            "scripts/testing/test-hyperd-unattended-sudo-wildcards.py"
        ]
        self.assertGreaterEqual(budget["timeout_s"], 300)
        self.assertTrue(budget["reason"].strip())


if __name__ == "__main__":
    unittest.main()

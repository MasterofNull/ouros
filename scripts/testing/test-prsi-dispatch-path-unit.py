#!/usr/bin/env python3
"""Test PRSI dispatch limits in the AI stack configuration."""

import re
import unittest
from pathlib import Path


class DispatchLimits(unittest.TestCase):
    def test_limits(self):
        source = (Path(__file__).resolve().parents[2] / "nix/modules/roles/ai-stack.nix").read_text()
        for kind, config, key in (
            ("services", "unitConfig", "StartLimitIntervalSec"),
            ("paths", "pathConfig", "TriggerLimitIntervalSec"),
        ):
            with self.subTest(unit=kind):
                unit = re.search(
                    rf"(?ms)^      systemd\.{kind}\.ai-prsi-rsi-dispatch = \{{(.*?)^      \}};",
                    source,
                )
                self.assertIsNotNone(unit)
                assert unit is not None
                self.assertRegex(
                    unit.group(1),
                    rf"{config} = \{{[^{{}}]*?\b{key} = 0;",
                )


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Contract validator for tests/features/*.feature Gherkin Hero Journeys."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANES = {"@vm-verifiable", "@host-hardware"}


class HeroJourneys(unittest.TestCase):
    def test_features(self):
        paths = sorted((ROOT / "tests/features").glob("*.feature"))
        self.assertGreaterEqual(len(paths), 5)
        for path in paths:
            with self.subTest(feature=path.name):
                self.validate(path.read_text())

    def validate(self, source):
        self.assertNotRegex(source, r"\b(?:aqos-(?:install-)?vm|ouros-land)\b")
        lines = [line.strip() for line in source.splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        self.assertTrue(lines)
        self.assertRegex(lines.pop(0), r"^Feature: \S")
        tags = set()
        scenarios = phase = 0
        for line in lines:
            if line.startswith("@"):
                tags.update(line.split())
                continue
            if line.startswith("Scenario: "):
                self.assertEqual(len(tags & LANES), 1)
                tags.clear()
                if scenarios:
                    self.assertEqual(phase, 3)
                scenarios += 1
                phase = 0
                continue
            self.assertFalse(tags)
            self.assertTrue(scenarios)
            self.assertRegex(line, r"^(Given|When|Then|And|But) \S")
            keyword = line.split()[0]
            if keyword in ("And", "But"):
                self.assertTrue(phase)
            else:
                self.assertEqual(keyword, ("Given", "When", "Then")[min(phase, 2)])
                phase = min(phase + 1, 3)
            refs = re.findall(r"`([^`]+)`", line)
            self.assertEqual(line.count("`"), 2 * len(refs))
            for ref in refs:
                name = ref.split()[0]
                candidates = [ROOT / name]
                if "/" not in name:
                    candidates.extend(ROOT / "scripts" / folder / name
                                      for folder in ("ai", "system"))
                self.assertTrue(any(p.resolve().is_relative_to(ROOT) and p.exists()
                                    for p in candidates), name)
        self.assertFalse(tags)
        self.assertEqual(phase, 3)
        self.assertGreaterEqual(scenarios, 2)


if __name__ == "__main__":
    unittest.main()

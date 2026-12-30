#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "scripts/ai/ouros-frontier-triage"
REGISTRY = "config/frontier-claim-cards.json"


class Triage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "config").mkdir()
        self.data = json.loads((ROOT / REGISTRY).read_text())
        self.card = self.data["cards"][0]

    def cli(self, *args, real=False, fail=False):
        command = [sys.executable, CLI, *args]
        if not real:
            (self.root / REGISTRY).write_text(json.dumps(self.data))
        command.extend(["--repo-root", str(ROOT if real else self.root)])
        env = os.environ.copy()
        env.pop("OUROS_REPO_ROOT", None)
        result = subprocess.run(command, capture_output=True, text=True, cwd=self.root, env=env)
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stderr if fail else result.stdout

    def test_real(self):
        self.cli("--check", real=True)
        self.assertIsInstance(json.loads(self.cli("--diff-prds", "--json", real=True)), list)

    def test_adopted(self):
        self.card["status"] = "adopted"
        for value in ("", "   "):
            with self.subTest(value=value):
                self.card["supersedes"] = value
                self.assertIn("supersedes", self.cli("--check", fail=True))

    def test_bounds(self):
        self.card["scores"]["effort"] = 6
        self.assertIn("effort", self.cli("--check", fail=True))

    def test_rank(self):
        cards = self.data["cards"]
        for card, tier, effort in zip(cards, "ABBA", (5, 2, 1, 4)):
            card["class"] = tier
            card["scores"]["effort"] = effort
        rows = json.loads(self.cli("--rank", "--json"))
        self.assertEqual([r["id"] for r in rows], [cards[i]["id"] for i in (3, 0, 2, 1)])

    def test_diff(self):
        agent = self.root / ".agent"
        agent.mkdir()
        self.card["class"] = "B"
        name = self.card["target_prds"][0]
        (agent / name).write_text("status: active")
        (agent / "WORKAROUND-REGISTER.md").write_text(self.card["supersedes"])
        rows = json.loads(self.cli("--diff-prds", "--json"))
        self.assertEqual(rows[0]["prd"], name)
        self.assertIn("Compress", rows[1]["action"])
        for status in ("**Status:** Retired", "- **Status:** Completed", "- **Status**: Archived"):
            with self.subTest(status=status):
                (agent / name).write_text(status)
                rows = json.loads(self.cli("--diff-prds", "--json"))
                self.assertFalse(any(row.get("prd") == name for row in rows))


if __name__ == "__main__":
    unittest.main()

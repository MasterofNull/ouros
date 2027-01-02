#!/usr/bin/env python3
"""Review prompts use plan lint while implementers need a complete brief."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class ReviewPromptLint(unittest.TestCase):
    def test_role_specific_lint(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(dir=root / ".agents/delegation") as directory:
            prompt = Path(directory) / "prompt-gemini-review.md"
            prompt.write_text("Independent review. Check the diff for regressions.\n" * 9)

            def run(role):
                return subprocess.run(
                    [root / "scripts/ai/delegate-to-gemini", "--role", role,
                     "--mode", "plan",
                     "--print-prompt", "--prompt-file", prompt],
                    cwd=root, capture_output=True, text=True,
                    env=dict(os.environ, AQ_DELEGATION_DIR=directory, AQ_BRIEF_LINT_FAIL_FROM="2020-01-01"),
                )

            for role in ("review", "reviewer"):
                review = run(role)
                self.assertEqual(review.returncode, 0, review.stderr)
                self.assertIn("Independent review", review.stdout)
            implement = run("implement")
            self.assertNotEqual(implement.returncode, 0, implement.stderr)
            self.assertIn("LB003", implement.stderr)


if __name__ == "__main__":
    unittest.main()

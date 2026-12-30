#!/usr/bin/env python3
"""Exercise the conformal routing CLI and its metamorphic properties."""

import json
import secrets
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "ai" / "ouros-conformal-gate"


class ConformalGateTests(unittest.TestCase):
    def invoke(self, scores: str, *args: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            path.write_text(scores, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(GATE), "--scores-json", str(path), *args],
                capture_output=True,
                text=True,
                check=False,
            )

    def calibrate(self, scores: list[int], *args: str) -> dict[str, float | str]:
        process = self.invoke(json.dumps(scores), *args)
        self.assertEqual(process.returncode, 0, process.stderr)
        result: dict[str, float | str] = json.loads(process.stdout)
        return result

    def test_rank(self) -> None:
        result = self.calibrate(list(range(19)), "--candidate-score", "18")
        self.assertEqual(result["q_hat"], 18)
        self.assertEqual(result["coverage_lower_bound"], 0.95)
        self.assertEqual(result["decision"], "local_ok")
        small = self.calibrate([1, 2])
        self.assertEqual(small["coverage_lower_bound"], 2 / 3)
        self.assertNotIn("decision", small)

    def test_under_calibrated(self) -> None:
        result = self.calibrate([1, 2], "--alpha", "0.05", "--candidate-score", "0.1")
        self.assertEqual(result["decision"], "escalate")

    def test_decimal_rank(self) -> None:
        result = self.calibrate(list(range(1, 10)), "--alpha", "0.7")
        self.assertEqual(result["q_hat"], 3)

    def test_permutation(self) -> None:
        scores = list(range(19))
        args = ("--alpha", "0.25", "--candidate-score", "15")
        expected = self.calibrate(scores, *args)
        self.assertEqual(expected["q_hat"], 14)
        self.assertEqual(expected["decision"], "escalate")
        secrets.SystemRandom().shuffle(scores)
        self.assertEqual(self.calibrate(scores, *args), expected)

    def test_monotonicity(self) -> None:
        scores = list(range(19))
        thresholds = [
            self.calibrate(scores, "--alpha", alpha)["q_hat"]
            for alpha in ("0.8", "0.5", "0.25", "0.05")
        ]
        self.assertEqual(thresholds, [3, 9, 14, 18])
        decisions = [
            self.calibrate(scores, "--candidate-score", str(score))["decision"]
            for score in (17, 18, 19, 20)
        ]
        self.assertEqual(decisions, ["local_ok", "local_ok", "escalate", "escalate"])

    def test_invalid(self) -> None:
        for scores in ("[]", "{", "[true]", "[NaN]", '["1"]'):
            self.assertEqual(self.invoke(scores).returncode, 1)
        for alpha in ("-1", "0", "1", "2", "nan"):
            self.assertEqual(self.invoke("[1]", "--alpha", alpha).returncode, 1)


if __name__ == "__main__":
    unittest.main()

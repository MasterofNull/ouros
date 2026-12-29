#!/usr/bin/env python3
"""Regression tests for the aq-land Round-3 Macro Circuit Breaker (YIELD-GUARD-1)."""

import runpy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

land = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ai" / "aq-land"))


class RoundBreakerTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.review = land["Land"].__new__(land["Land"])
        self.review.dir = Path(directory.name)
        self.review.branch = "slice"
        self.review.a = SimpleNamespace(macro_review_ref=None)

    def add_rounds(self, count: int) -> None:
        for index in range(count):
            output = self.review.dir / f"review-{index}.out"
            output.write_text("Review-Disposition: REQUEST_CHANGES\n")

    def test_below_threshold(self) -> None:
        for count in range(3):
            with self.subTest(count=count):
                self.add_rounds(count)
                self.review.check_round_breaker()

    def test_missing_argument(self) -> None:
        self.add_rounds(3)
        with self.assertRaisesRegex(land["Stop"], "Round-3 circuit breaker"):
            self.review.check_round_breaker()

    def test_invalid_reference(self) -> None:
        self.add_rounds(3)
        ref = self.review.dir / "macro.md"
        self.review.a.macro_review_ref = ref
        for state in ("missing", "empty"):
            with self.subTest(state=state), self.assertRaisesRegex(land["Stop"], "existing non-empty file"):
                self.review.check_round_breaker()
            ref.touch()

    def test_valid_reference(self) -> None:
        self.add_rounds(3)
        ref = self.review.dir / "macro.md"
        ref.write_text("Split the slice")
        self.review.a.macro_review_ref = ref
        self.review.check_round_breaker()

    def test_last_disposition_wins(self) -> None:
        self.add_rounds(2)
        (self.review.dir / "review-mixed.out").write_text(
            "Review-Disposition: REQUEST_CHANGES\nReview-Disposition: PASS_WITH_FOLLOWUPS\n"
        )
        self.review.check_round_breaker()


if __name__ == "__main__":
    unittest.main()

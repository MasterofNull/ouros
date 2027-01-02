#!/usr/bin/env python3
"""Purpose: Verify admission controller v3 policy checks."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


class Admission(unittest.TestCase):
    def setUp(self):
        self.doc = dict(schema_version="3.0.0", kind="local_waiver", candidate_sha="a"*40,
                        tree_sha="b"*40, policy_revision="1", scope="local", issued_by="owner",
                        expires_at="2027-01-01T00:00:00Z", assurance_deficit="missing review",
                        never_a_review_receipt=True)

    def check(self, expected, *flags):
        cli = Path(__file__).resolve().parents[1] / "governance/ouros-admission-v3"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text(json.dumps(self.doc))
            result = subprocess.run([cli, "verify", "--file", path, "--candidate-sha", "a"*40,
                                     "--tree-sha", "b"*40, "--now", "2026-12-30T00:00:00Z",
                                     "--json", *flags], capture_output=True)
        self.assertEqual(result.returncode, int(not expected), result.stderr)
        self.assertEqual(json.loads(result.stdout), {"valid": expected})

    def test_grant(self):
        del self.doc["assurance_deficit"], self.doc["never_a_review_receipt"]
        self.doc.update(kind="grant", author_lane="a", reviewer_lane="b")
        self.check(True)
        self.doc.update(reviewer_lane=" A ")
        self.check(False)

    def test_waiver(self):
        self.check(True)
        self.check(False, "--review-receipt")

    def test_invalid(self):
        for key, value in dict(candidate_sha="c"*40, tree_sha="c"*40, issued_by="peer",
                               assurance_deficit=" ", never_a_review_receipt=1,
                               scope="review_receipt", expires_at="2026-12-30T00:00:00Z").items():
            with self.subTest(key=key):
                old = self.doc[key]
                self.doc[key] = value
                self.check(False)
                self.doc[key] = old


if __name__ == "__main__":
    unittest.main()

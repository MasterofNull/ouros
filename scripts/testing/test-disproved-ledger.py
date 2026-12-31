#!/usr/bin/env python3
"""Exercise ledger persistence, deduplication and summary limits."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ai" / "lib"))
from disproved_ledger import load_disproved, record_disproved, render_disproved_summary


class LedgerTest(unittest.TestCase):
    def test_hints(self):
        cli = Path(__file__).resolve().parents[1] / "ai" / "aq-hints"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "history.jsonl"

            def hints(fmt):
                result = subprocess.run(
                    [sys.executable, str(cli), "systemd", "--format=" + fmt],
                    env=dict(os.environ, AQ_DISPROVED_LEDGER=str(path)),
                    capture_output=True, text=True,
                )
                self.assertIn(result.returncode, (0, 2), result.stderr)
                return result.stdout

            heading = "Disproved Hypotheses (do not repeat):"
            self.assertNotIn("disproved_hypotheses", json.loads(hints("json")))
            self.assertNotIn(heading, hints("text"))
            path.write_text("invalid\n")
            record_disproved(path, head_sha="a", gate="boot",
                             hypothesis="Restart Systemd", failure_signal="unit missing")
            matches = json.loads(hints("json"))["disproved_hypotheses"]
            self.assertEqual(matches[0]["hypothesis"], "Restart Systemd")
            self.assertEqual(matches[0]["failure_signal"], "unit missing")
            self.assertIn(heading + "\n- Restart Systemd (unit missing)", hints("text"))

    def test_history(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "slice" / "history.jsonl"
            self.assertEqual(render_disproved_summary(path), "")
            failure = dict(gate="lint", hypothesis="try A", failure_signal="failed")
            first = record_disproved(path, head_sha="a", **failure)
            self.assertEqual(record_disproved(path, head_sha="b", lane="other", **failure), first)
            with path.open("ab") as stream:
                stream.write(b"{}\ninvalid\n\xff")
            failure["hypothesis"] = "B" * 1000
            second = record_disproved(path, head_sha="b", **failure)
            self.assertEqual(load_disproved(path), [first, second])
            self.assertEqual(load_disproved(path, 1), [second])
            self.assertEqual(load_disproved(path, 0), [])
            self.assertEqual(len(render_disproved_summary(path)), 800)
            self.assertEqual(render_disproved_summary(path, max_chars=0), "")


if __name__ == "__main__":
    unittest.main()

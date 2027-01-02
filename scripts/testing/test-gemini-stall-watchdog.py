#!/usr/bin/env python3
"""Exercise the blocking Gemini watchdog and fleet status without live services."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


AI = Path(__file__).resolve().parents[1] / "ai"


class Watchdog(unittest.TestCase):
    def test_silent_group(self):
        lines = (AI / "delegate-to-gemini").read_text().splitlines()[469:560]
        block = "\n".join(lines)
        self.assertIn("GEMINI_FIRST_BYTE_TIMEOUT_SECS", block)
        start = block.index("pgroup_init")
        end = block.index("set -e", start)
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "output"
            script = """
source lib/pgroup.sh
output_file=$1
cmd=(bash -c 'sleep 30 & wait')
run() {
""" + block[start:end] + """
return "$exit_code"
}
run
"""
            result = subprocess.run(
                ["bash", "-c", script, "test", str(log)], cwd=AI,
                env=dict(os.environ, GEMINI_FIRST_BYTE_TIMEOUT_SECS="2"),
                timeout=6, capture_output=True,
            )
            self.assertEqual(result.returncode, 124, result.stderr)
            self.assertIn("zero-output stall", log.read_text())

    def test_dead_pid(self):
        source = (AI / "aq-fleet-monitor").read_text()
        namespace = {"os": os, "RUNNING_STATES": ("running",)}
        exec("from __future__ import annotations\n" + source[
            source.index("def pid_is_alive"):source.index("def stall_reason")
        ], namespace)
        child = subprocess.Popen(["true"])
        child.wait()
        record = {"status": "running", "pid": child.pid}
        self.assertEqual(namespace["display_status"](record), "FAILED (dead pid)")
        record["pid"] = os.getpid()
        self.assertEqual(namespace["display_status"](record), "running")


if __name__ == "__main__":
    unittest.main()

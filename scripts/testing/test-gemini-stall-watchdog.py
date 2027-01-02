#!/usr/bin/env python3
"""Exercise the blocking Gemini watchdog and fleet status without live services."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


AI = Path(__file__).resolve().parents[1] / "ai"


class Watchdog(unittest.TestCase):
    def test_wait_pid(self):
        source = (AI / "delegate-to-gemini").read_text()
        self.assertIn('registry_append "$id" "$prompt" "$rel_output" "$wait_pid"', source)
        self.assertIn('wait_pid=$$', source)

    def test_silent_group(self):
        self.run_group("2")

    def test_buffered(self):
        self.run_group(None)

    def run_group(self, timeout):
        source = (AI / "delegate-to-gemini").read_text()
        block = source[source.index("pgroup_init", source.index("Running in blocking mode")):]
        start = 0
        end = block.index("set -e", start)
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "output"
            script = """
source lib/pgroup.sh
output_file=$1
cmd=(bash -c 'echo $$ > child; sleep 30 & echo $! > grandchild; wait')
run() {
""" + block[start:end] + """
return "$exit_code"
}
run
"""
            env = os.environ.copy()
            env.pop("GEMINI_FIRST_BYTE_TIMEOUT_SECS", None)
            if timeout:
                env["GEMINI_FIRST_BYTE_TIMEOUT_SECS"] = timeout
            else:
                script = script.replace("sleep 30", "sleep 2").replace("wait')", "wait; echo complete')")
                script = script.replace("local deadline=", "SECONDS=181; local deadline=").replace(
                    "10#$timeout))", "10#$timeout - 180))", 1)
            script = script.replace("source lib/pgroup.sh", f"source {AI}/lib/pgroup.sh")
            result = subprocess.run(
                ["bash", "-c", script, "test", str(log)], cwd=directory,
                env=env,
                timeout=6, capture_output=True,
            )
            if not timeout:
                self.assertEqual(result.returncode, 0)
                self.assertIn("complete", log.read_text())
                return
            for name in ("child", "grandchild"):
                pid = int((Path(directory) / name).read_text())
                stat = Path(f"/proc/{pid}/stat")
                if stat.exists():
                    self.assertEqual(stat.read_text().split()[2], "Z")
            self.assertNotIn("GEMINI_LANE_UNAVAILABLE", log.read_text())
            self.assertIn("GEMINI_STALL_TIMEOUT", log.read_text())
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
        self.assertEqual(namespace["display_status"](record), "failed")
        badge, detail = namespace["dead_pid_badge"](record, "failed")
        self.assertEqual(badge, "[bold red]✗ DEAD PID[/bold red]")
        self.assertEqual(detail, f"dead pid {child.pid}")
        record["pid"] = os.getpid()
        self.assertEqual(namespace["display_status"](record), "running")


if __name__ == "__main__":
    unittest.main()

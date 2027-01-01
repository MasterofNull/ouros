#!/usr/bin/env python3
"""Check the canary audit window and event counting without accessing audit logs."""

import json
import sys
import tempfile
import runpy
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import Mock, patch


class CanaryWindowTest(unittest.TestCase):
    def test_large_window_replay(self):
        self.check_sweeps(600, [(600, 600, 1), (600, 0, 0)])

    def test_window_rollover(self):
        self.check_sweeps(1, [(1, 1, 1), (2, 1, 1), (2, 0, 0)])

    def check_sweeps(self, count, sweeps):
        monitor = Path(__file__).resolve().parents[1] / "security" / "aq-active-defense-monitor.py"
        run_once = runpy.run_path(str(monitor))["run_once"]
        alert = Mock(return_value="alert")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state = root / "state.json"
            run_once.__globals__.update(
                STATE_DIR=root, STATE_FILE=state, STATUS_FILE=root / "status.json",
                _scrape_tarpit=lambda: dict(reachable=False, external_connections=0, total_connections=0),
                _read_crowdsec=lambda: dict(active_bans=0),
                _push_alert=alert,
            )
            with patch.dict(sys.modules, nats_events=Mock()):
                previous = 0
                for total, new, alerts in sweeps:
                    output = "\n".join(
                        f"type=SYSCALL msg=audit({total * 100}:{index}): uid=1000"
                        for index in range(count)
                    )
                    with patch("subprocess.run", return_value=CompletedProcess([], 0, output)):
                        result = run_once()
                    published = json.loads((root / "status.json").read_text())["canary_vault"]
                    self.assertEqual(published["trips_total"], total)
                    self.assertNotIn("event_ids", published)
                    self.assertEqual(published["window_trips"], count)
                    self.assertEqual(published["trips_total"] - previous, new)
                    previous = total
                    self.assertEqual(len(result["alerts_emitted_last_run"]), alerts)
                    self.assertEqual(json.loads(state.read_text())["canary_trips"], total)
            self.assertEqual(alert.call_count, sum(row[2] for row in sweeps))

    def test_recent_trips(self):
        monitor = Path(__file__).resolve().parents[1] / "security" / "aq-active-defense-monitor.py"
        read_trips = runpy.run_path(str(monitor))["_read_canary_trips"]
        with patch("subprocess.run") as run, patch.object(Path, "is_dir", return_value=False):
            run.side_effect = [
                CompletedProcess([], 0, "active"),
                CompletedProcess([], 0, "msg=audit(123:1)\nmsg=audit(123:1)"),
            ]
            result = read_trips()

        searches = [call.args[0] for call in run.call_args_list if call.args[0][0] == "ausearch"]
        self.assertEqual(searches, [["ausearch", "-k", "aq_canary_trip", "-ts", "recent", "--raw"]])
        self.assertEqual(result["trips_total"], 1)


if __name__ == "__main__":
    unittest.main()

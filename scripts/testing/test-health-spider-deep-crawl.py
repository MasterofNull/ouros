#!/usr/bin/env python3
"""Exercise health spider host probes and RSI diagnostics without live services."""

import importlib.machinery
import logging
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
spider = importlib.machinery.SourceFileLoader("spider", str(root / "scripts/ai/aq-health-spider")).load_module()


class Crawl(unittest.TestCase):
    def test_cursor(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor"
            with patch.object(spider, "_host_output", side_effect=[
                'apparmor="DENIED"\n-- cursor: first\n', "-- cursor: second\n"
            ]) as run:
                state, alerts = spider._apparmor_denials_probe_state(path)
                self.assertEqual((state, alerts[0]["type"]), ("unhealthy", "apparmor_denials"))
                self.assertIn("--since", run.call_args.args[0])
                self.assertEqual(spider._apparmor_denials_probe_state(path), ("healthy", []))
                self.assertEqual(run.call_args.args[0][-2:], ["--after-cursor", "first"])
                self.assertEqual(path.read_text(), "second")

    def test_churn(self):
        for result, count in [("timeout", 0), ("success", 3), ("success", 2)]:
            output = f"Id=ai-test.service\nResult={result}\nNRestarts={count}\nActiveState=active\n"
            with patch.object(spider, "_host_output", return_value=output):
                state, alerts = spider._systemd_timeout_churn_probe_state()
                if count == 2:
                    self.assertEqual((state, alerts), ("healthy", []))
                else:
                    self.assertEqual((state, alerts[0]["type"]), ("unhealthy", "systemd_unit_churn"))

    def test_warning(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            spider, "_rsi_reconcile_suppressed", return_value=False
        ), patch.object(spider.subprocess, "run", return_value=CompletedProcess([], 2, "", "failure")):
            with self.assertLogs(spider.logger, logging.WARNING) as logs:
                spider._maybe_run_rsi_reconcile_and_archive(1, state_path=Path(directory) / "state")
            self.assertIn("rc=2): failure", logs.output[0])


if __name__ == "__main__":
    unittest.main()

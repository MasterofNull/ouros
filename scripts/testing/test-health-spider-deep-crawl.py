#!/usr/bin/env python3
"""Exercise health spider host probes and RSI diagnostics without live services."""

import asyncio
import importlib.machinery
import logging
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
spider = importlib.machinery.SourceFileLoader("spider", str(root / "scripts/ai/ouros-health-spider")).load_module()


class Crawl(unittest.TestCase):
    def test_host_alerts(self):
        handler = spider.HealthSpider.__new__(spider.HealthSpider)
        with tempfile.TemporaryDirectory() as directory, patch.object(spider, "_emit_event"), patch.object(
            spider, "push", return_value=False
        ) as push, patch.object(spider, "_trigger_alert_to_drop"), patch.object(
            spider, "_build_alert_remediation_meta", return_value={}
        ):
            cases = [
                (lambda: spider._apparmor_denials_probe_state(Path(directory) / "cursor"),
                 'apparmor="DENIED" profile=test\napparmor="DENIED" profile=other', "AppArmor denials detected",
                 "health-spider:apparmor-denials", '2\napparmor="DENIED" profile=test'),
                (spider._systemd_timeout_churn_probe_state,
                 "Id=ai-test.service\nResult=timeout\nNRestarts=4", "Systemd unit timeout/restart churn",
                 "health-spider:systemd-unit-churn", "ai-test.service (Result=timeout, NRestarts=4)"),
            ]
            for probe, output, title, key, detail in cases:
                with self.subTest(title=title), patch.object(spider, "_host_output", return_value=output):
                    push.reset_mock()
                    _, alerts = probe()
                    with self.assertLogs(spider.logger, logging.WARNING):
                        self.assertTrue(asyncio.run(handler.handle_anomaly(alerts[0])))
                    push.assert_called_once()
                    sent = push.call_args.kwargs
                    self.assertEqual((sent["title"], sent["dedup_key"], sent["severity"]), (title, key, "high"))
                    self.assertIn(detail, sent["detail"])

    def test_cursor(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor"
            with patch.object(spider, "_host_output", side_effect=[
                'apparmor="DENIED"\n-- cursor: first\n', "-- cursor: second\n"
            ]) as run:
                state, alerts = spider._apparmor_denials_probe_state(path)
                self.assertEqual((state, alerts[0]["type"]), ("unhealthy", "apparmor_denials"))
                command = run.call_args.args[0]
                self.assertIn("--since", command)
                self.assertIn("_TRANSPORT=audit", command)
                self.assertIn("_TRANSPORT=kernel", command)
                self.assertNotIn("-k", command)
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

#!/usr/bin/env python3
"""Exercise watchd contracts without running host security checks."""

import json
import re
import runpy
import subprocess
import sys
import unittest
import tempfile
import os
from unittest.mock import Mock, patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "scripts/ai/ouros-event-watchd"
os.environ["OUROS_REPO_ROOT"] = str(ROOT)
watch = runpy.run_path(str(CLI))


class Watchd(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = Path(tmp.name)
        globals_ = watch["sweep"].__globals__
        override = patch.dict(globals_, STATE=state, PENDING=state / "pending-alerts.jsonl")
        override.start()
        self.addCleanup(override.stop)
        self.report = state / "npm/latest-npm-security.json"
        self.report.parent.mkdir()
        self.report.write_text(json.dumps({"severity_counts": {"critical": 0, "high": 0}}))

    def test_incident(self):
        events, alerts = [], []
        watch["incident"]("demo.service", events.append, lambda **kw: alerts.append(kw))
        event = events[0]
        self.assertEqual(event["subject"], "ouros.health.unit_failed")
        self.assertEqual(event["unit"], "demo.service")
        self.assertEqual(event["severity"], "high")
        self.assertTrue(event["timestamp"] and event["host"])
        self.assertIn(event["unit"], alerts[0]["dedup_key"])

    def test_routes(self):
        for severity, routes in [("CRITICAL", ["hud", "gate", "audit"]),
                                 ("HIGH", ["alert", "rsi"]), ("MEDIUM", ["digest"]),
                                 ("LOW", ["digest"])]:
            data = json.dumps({"severity": severity})
            output = subprocess.check_output([sys.executable, CLI, "route-event"], input=data.encode())
            self.assertEqual(json.loads(output)["routes"], routes)

    def test_sweep(self):
        events = []
        codes = iter([0, 1, 0, 0])
        self.assertEqual(watch["sweep"](lambda cmd: (next(codes), "{}"), events.append, lambda **kw: None), 0)
        self.assertEqual([e["check"] for e in events], list(watch["CHECKS"]))
        self.assertEqual([e["severity"] for e in events], ["low", "high", "low", "low"])

    def test_self_test(self):
        subprocess.check_call([sys.executable, CLI, "--self-test"])

    def test_anomalies(self):
        for group, key in (("canary_vault", "trips_total"), ("crowdsec", "active_bans")):
            results = [watch["anomalous"]("active-defense", json.dumps({group: {key: n}}))
                       for n in (1, 1, 0, 1)]
            self.assertEqual(results, [True, group == "canary_vault", False, True])

    def test_sliding_window_and_tarpit(self):
        for trip in ("first", "replacement"):
            data = {"canary_vault": {"trips_total": 1, "latest_trip_id": trip}}
            self.assertTrue(watch["anomalous"]("active-defense", json.dumps(data)))
        self.assertTrue(watch["anomalous"](
            "active-defense",
            '{"ssh_tarpit": {"open_clients": 1, "total_connections": 2, "external_connections": 1}}',
        ))
        self.assertFalse(watch["anomalous"](
            "active-defense",
            '{"ssh_tarpit": {"open_clients": 0, "total_connections": 2, "external_connections": 0}}',
        ))

    def test_npm_findings(self):
        for marker in ("critical", "high"):
            def monitor(cmd):
                if cmd == watch["CHECKS"]["npm-security"]:
                    self.assertEqual(cmd[-4:], ["--repo-root", str(ROOT),
                                                "--output-dir", str(watch["STATE"] / "npm")])
                    counts = {"high": 0, "critical": 0}
                    counts[marker] = 1
                    self.report.write_text(json.dumps({"severity_counts": counts}))
                return 0, ""

            self.check_queue(monitor, False, "npm-security")

    def test_file_alert(self):
        def monitor(cmd):
            if cmd == watch["CHECKS"]["mcp-process"]:
                Path(os.environ["ALERT_DIR"], "new.jsonl").write_text("{}")
            return 0, ""

        self.check_queue(monitor, False, "mcp-process")

    def check_queue(self, runner, active, name):
        with tempfile.TemporaryDirectory() as tmp:
            queue = Path(tmp, "queue")
            alerts = Path(tmp, "alerts")
            alerts.mkdir()
            (alerts / "old.json").write_text("{}")
            events = []
            with patch.dict(os.environ, ATTENTION_QUEUE_DIR=str(queue),
                            ALERT_DIR=str(alerts), MCP_INTEGRITY_ALERT_DIR=str(alerts)), \
                    patch.dict(sys.modules):
                sys.modules.pop("attention_queue", None)
                self.assertEqual(watch["sweep"](runner, events.append, active=active), 0)
                with patch.dict(os.environ, STATE_DIRECTORY=tmp, AQ_LIB_DIR=str(CLI.parent / "lib")):
                    watch["forward"]()
                    watch["forward"]()
            self.assertEqual([event["check"] for event in events if event["severity"] == "high"], [name])
            self.assertFalse(list(queue.glob("tmp*.json")))
            self.assertIn(name, (queue / "ATTENTION.json").read_text())

    def test_forward_both_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            hourly = Path(tmp, "hourly")
            hourly.mkdir()
            pending = watch["forward"].__globals__["PENDING"]
            for path in (pending, hourly / pending.name):
                path.write_text(json.dumps([{"host": "test"}, path.parent.name]) + "\n")
            with patch.dict(os.environ, STATE_DIRECTORY=tmp, OUROS_SECURITY_WATCH_STATE=str(hourly),
                            AQ_LIB_DIR=str(CLI.parent / "lib")), patch.dict(sys.modules, attention_queue=Mock()):
                watch["forward"]()
                watch["forward"]()
                self.assertEqual(sys.modules["attention_queue"].push.call_count, 2)

    def test_module(self):
        module = (ROOT / "nix/modules/services/ouros-watchd.nix").read_text()
        for token in ("pkgs.jq", "pkgs.util-linux", "MCP_INTEGRITY_BASELINE",
                      "ATTENTION_QUEUE_DIR", "ALERT_DIR", 'User = "root"',
                      'OnUnitActiveSec = "20s"', "--active-defense", "--hourly",
                      "services.ourosWatchd", "cfg.enable", "cfg.consolidate",
                      "ouros-incident@", "incident %i", "ouros-security-watch",
                      "User = config.mySystem.primaryUser", "ouros-watchd-forwarder",
                      "sha256sum",
                      "MCP_SERVER_DIR = mcpServerDir", "MCP_INTEGRITY_BASELINE = mcpIntegrityBaseline", "security-sweep --once", "OnFailure"):
            self.assertIn(token, module)
        self.assertTrue(re.search(r"serviceConfig\s*=\s*commonServiceConfig\s*//", module))
        shared = module.split("  security = {", 1)[1].split("\nin {", 1)[0]
        hourly = module.split("ouros-security-watch =", 1)[1].split("ouros-active-defense =", 1)[0]
        self.assertNotIn('User = "root"', shared + hourly)
        self.assertNotIn("repoPath", shared + hourly)
        self.assertIn('StateDirectory = "ouros-watchd"', module)
        self.assertIn('StateDirectory = "ouros-security-watch"', hourly)
        self.assertIn('OUROS_WATCHD_STATE = "/var/lib/ouros-security-watch"', hourly)
        self.assertNotIn("/var/lib/ouros-watchd", hourly)
        self.assertIn('User = "ai-audit"', hourly)
        self.assertIn('AmbientCapabilities = ["CAP_SYS_PTRACE"];', hourly)
        self.assertIn('CapabilityBoundingSet = ["CAP_SYS_PTRACE"];', hourly)
        self.assertIn('OUROS_REPO_ROOT = "${../../../.}"', hourly)


if __name__ == "__main__":
    unittest.main()

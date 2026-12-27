#!/usr/bin/env python3
"""Test tarpit sweeps and desktop USB policy."""
import json
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]


class Defense(unittest.TestCase):
    def test_sweeps(self):
        run = runpy.run_path(str(ROOT / "scripts/security/aq-active-defense-monitor.py"))["run_once"]
        alert = Mock(return_value="alert")
        with tempfile.TemporaryDirectory() as directory, patch("http.client.HTTPConnection") as http:
            state = Path(directory) / "state"
            state.write_text(json.dumps({"tarpit_connections": 0, "external_connections": 0}))
            run.__globals__.update(STATE_DIR=state.parent, STATE_FILE=state,
                                   STATUS_FILE=state.parent / "status", _push_alert=alert,
                                   _read_canary_trips=lambda: {"trips_total": 0}, _read_crowdsec=lambda: {"active_bans": 0})
            response = http.return_value.getresponse.return_value
            response.status = 200
            probes = "".join(
                f'endlessh_client_open_count{{country="Geohash off",ip="{ip}",location="Geohash off"}} 2\n'
                for ip in ("127.0.0.1", "::1")
            )
            response.read.return_value = probes.encode()
            result = run()
            self.assertEqual(result["ssh_tarpit"].get("loopback_probes"), 4)
            self.assertEqual(result["ssh_tarpit"]["external_connections"], 0)
            self.assertEqual(result["recent_events"], [])
            alert.assert_not_called()
            ip = "203.0.113.42"
            response.read.return_value = (probes + f'endlessh_client_open_count{{ip="{ip}"}} 3\n'
                                          + f'endlessh_client_trapped_time_seconds{{ip="{ip}"}} 7.5').encode()
            result = run()
            self.assertEqual(result["ssh_tarpit"]["external_ips"], {ip: 3})
            self.assertEqual(result["ssh_tarpit"]["external_connections"], 3)
            self.assertEqual(result["recent_events"][0]["kind"], "ssh_tarpit_trap")
            alert.assert_called_once()
            self.assertEqual(alert.call_args.kwargs["severity"], "high")
            for key in ("title", "detail"):
                self.assertIn(ip, alert.call_args.kwargs[key])
            self.assertIn("7.5", alert.call_args.kwargs["detail"])
            run()
            alert.assert_called_once()
            # A new low-count IP must be named instead of an older higher-count IP.
            new_ip = "198.51.100.7"
            response.read.return_value = (
                probes
                + f'endlessh_client_open_count{{ip="{ip}"}} 3\n'
                + f'endlessh_client_trapped_time_seconds{{ip="{ip}"}} 7.5\n'
                + f'endlessh_client_open_count{{ip="{new_ip}"}} 1\n'
                + f'endlessh_client_trapped_time_seconds{{ip="{new_ip}"}} 2.0\n'
            ).encode()
            run()
            self.assertEqual(alert.call_count, 2)
            self.assertIn(new_ip, alert.call_args.kwargs["title"])
            self.assertNotIn(ip, alert.call_args.kwargs["title"])
            self.assertIn(new_ip, alert.call_args.kwargs["detail"])
            self.assertNotIn(ip, alert.call_args.kwargs["detail"])

    def test_usb(self):
        policy = (ROOT / "nix/modules/hardware/peripherals.nix").read_text()
        self.assertIn("usbcore.autosuspend=-1", policy)
        self.assertIn('SUBSYSTEM=="usb", ATTR{bDeviceClass}=="09", ATTR{power/control}="on"', policy)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Exercise boot verdicts without querying the host."""
import contextlib
import io
import json
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class BootVerifyTest(unittest.TestCase):
    def verify(self, units: str, marker_text: str = "{}") -> tuple[int, dict[str, object]]:
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "pending.json"
            marker.write_text(marker_text)
            script = Path(__file__).resolve().parents[1] / "system" / "ouros-boot-verify"
            main = runpy.run_path(str(script))["main"]
            output = io.StringIO()
            with patch.dict(main.__globals__, {"run_core_probes": lambda **kwargs: []}), contextlib.redirect_stdout(output):
                code = main(["--state-dir", directory, "--dry-run", "--json", "--mock-failed-units", units])
            self.assertEqual(list(Path(directory).iterdir()), [marker])
            self.assertEqual(marker.read_text(), marker_text)
            return code, json.loads(output.getvalue())

    def test_previous_system(self) -> None:
        _, report = self.verify("a.service", '{"previous_system":"/nix/store/previous"}')
        self.assertEqual(report["rollback_command"], "sudo /nix/store/previous/bin/switch-to-configuration switch")

    def test_systemctl_errors(self) -> None:
        script = Path(__file__).resolve().parents[1] / "system" / "ouros-boot-verify"
        verify = runpy.run_path(str(script))["verify_boot"]
        for error in (OSError("unavailable"), subprocess.TimeoutExpired("systemctl", 10)):
            with self.subTest(error=error), tempfile.TemporaryDirectory() as directory:
                state = Path(directory)
                (state / "pending.json").write_text("{}")
                overrides = {
                    "run_core_probes": lambda **kwargs: [],
                    "_emit_failure_alerts": lambda **kwargs: {"sent": True},
                }
                with patch.dict(verify.__globals__, overrides), patch("subprocess.run", side_effect=error):
                    code, report = verify(state_dir=state)
                self.assertEqual(code, 1)
                self.assertEqual(report["failed_checks"], ["systemctl"])
                self.assertFalse(report["checks"][0]["ok"])
                self.assertEqual(report["checks"][0]["detail"], str(error))
                self.assertEqual(report["alerts"], {"sent": True})
                self.assertEqual(json.loads((state / "failed.json").read_text()), report)

    def test_clean(self) -> None:
        code, report = self.verify("")
        self.assertEqual(code, 0)
        self.assertEqual(report["status"], "healthy")
        self.assertEqual(report["failed_units"], [])

    def test_failed(self) -> None:
        code, report = self.verify("a.service, b.service")
        self.assertNotEqual(code, 0)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["failed_units"], ["a.service", "b.service"])
        self.assertEqual(report["rollback_command"], "sudo nixos-rebuild switch --rollback")
        self.assertIn("git bisect", str(report["bisect_hint"]))


if __name__ == "__main__":
    unittest.main()

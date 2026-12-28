#!/usr/bin/env python3
"""Exercise live flush probes without mutating a running dashboard."""

import json
import runpy
import subprocess
import sys
from email.message import Message
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

script = Path(__file__).resolve().parents[1] / "system/ouros-live-flush"
probes = runpy.run_path(str(script))


def main() -> None:
    with patch("subprocess.run") as run:
        result = run.return_value
        result.stderr = ""
        result.stdout = "clean"
        audit = probes["journalctl_denials"]
        assert audit("today") == "pass"
        signatures = [
            "status=226/NAMESPACE", 'AppArmor="denied"', "ModuleNotFoundError",
            "Can't handle RDB format", "Out of memory: Killed process",
        ]
        for signature in signatures:
            result.stdout = signature
            assert audit("today").startswith("1 matches")
        result.stdout = "\n".join(signatures) + " private"
        report = audit("today")
        assert report.startswith("5 matches") and "private" not in report
        assert signatures[-1] not in report

    with patch.dict(probes["auth_probe"].__globals__, urlopen=MagicMock()) as namespace:
        request = namespace["urlopen"]
        for code in (401, 403, 404):
            request.side_effect = HTTPError("", code, "", Message(), None)
            expected = "pass" if code != 404 else "skip: route not installed"
            assert probes["auth_probe"]("https://example.invalid") == expected
        request.side_effect = None
        request.return_value.__enter__.return_value.status = 200
        assert probes["auth_probe"]("https://example.invalid") == "unexpected HTTP 200"

    result = json.loads(subprocess.check_output([sys.executable, str(script), "--dry-run", "--json"]))
    assert result["ok"]
    for key in ("journalctl_denials", "POST /api/firewall/captive-portal/enable"):
        assert result["checks"][key] == "planned"
    print("live flush probes passed")


if __name__ == "__main__":
    main()

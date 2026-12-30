#!/usr/bin/env python3
"""Exercise live flush probes without mutating a running dashboard."""

import io
import json
import runpy
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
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

        assert "-q" not in run.call_args.args[0]
        result.stderr = "Hint: You are currently not seeing messages from other users and the system"
        assert audit("today") == "journal access incomplete"
        result.stderr = ""
        result.stdout = "ouros-boot-verify.service journalctl_denials: " + report
        assert audit("today") == "pass"
        result.stdout += "\n" + signatures[0]
        assert audit("today").startswith("1 matches")

    with patch.dict(probes["auth_probe"].__globals__, urlopen=MagicMock()) as namespace:
        request = namespace["urlopen"]
        for code in (401, 403, 404):
            request.side_effect = HTTPError("", code, "", Message(), None)
            expected = "pass" if code != 404 else "skip: route not installed"
            assert probes["auth_probe"]("https://example.invalid") == expected
        request.side_effect = None
        request.return_value.__enter__.return_value.status = 200
        assert probes["auth_probe"]("https://example.invalid") == "unexpected HTTP 200"

    dry = subprocess.run([sys.executable, str(script), "--dry-run", "--json"], capture_output=True, check=True)
    assert not dry.stderr
    result = json.loads(dry.stdout)
    assert result["ok"]
    for key in ("journalctl_denials", "GET /api/hardware/state"):
        assert result["checks"][key] == "planned"
    with tempfile.TemporaryDirectory() as directory:
        receipt = Path(directory) / "receipt.json"
        argv = [str(script), "--bin-dir", directory, "--write-receipt", str(receipt)]
        with patch.object(sys, "argv", argv), patch("subprocess.run") as run, redirect_stdout(io.StringIO()):
            run.return_value.stderr = ""
            run.return_value.stdout = ""
            run.side_effect = [run.return_value, run.return_value, subprocess.CompletedProcess([], 0, "a" * 40)]
            with patch("subprocess.check_output", side_effect=[b"[]", b'{"due_for_reeval": 0}']) as triage, \
                    patch.dict(probes["main"].__globals__, urlopen=MagicMock()) as namespace:
                response = namespace["urlopen"].return_value.__enter__.return_value
                response.read.side_effect = [b"{}", b"{}", b"[]", b"{}", b"{}"]
                response.status = 200
                assert probes["main"]() == 1
                assert triage.call_count == 2
                assert "--reeval-all" in triage.call_args_list[0].args[0]
        saved = json.loads(receipt.read_text())
        assert saved["git_sha"] == "a" * 40
        assert saved["checks"]["GET /api/health/layered"] == "invalid layered health response"
    print("live flush probes passed")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verify atomic receipt replacement, tmpfiles ownership, and dashboard AppArmor rules."""
import json
import os
import runpy
import tempfile
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
write_receipt = runpy.run_path(str(root / "scripts/system/ouros-live-flush"))["write_receipt"]

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "latest.json"
    path.write_text("old")
    path.chmod(0o444)
    with patch("os.replace", wraps=os.replace) as replace:
        write_receipt(path, {"ok": True})
        replace.assert_called_once()
        source, target = replace.call_args.args
        assert source.parent == path.parent and source != path and target == path
    assert json.loads(path.read_text()) == {"ok": True}
    assert path.stat().st_mode & 0o777 == 0o644

cli = (root / "nix/modules/core/ouros-cli.nix").read_text()
assert '"z /var/lib/ai-stack/flush/latest.json 0644 ${config.mySystem.primaryUser} root -"' in cli
policies = (root / "nix/modules/services/mcp-servers.nix").read_text()
profile = policies.split("profile command-center-dashboard-api flags=", 1)[1].split("\n          }", 1)[0]
rules = {line.strip() for line in profile.splitlines()}
assert {"owner /tmp/** rw,", "/sys/class/nvme/ r,", "@{PROC}/sys/kernel/random/uuid r,"} <= rules

#!/usr/bin/env python3
"""Hermetic Cargo test and CLI smoke test for crates/ouros-netwatch."""
import json
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
subprocess.run(["cargo", "test", "-p", "ouros-netwatch"], cwd=root, check=True)
with tempfile.TemporaryDirectory() as directory:
    log = Path(directory) / "events"
    log.write_text(json.dumps({"process": "/opt/non-store-bin", "dst_ip": "192.0.2.1"}), encoding="utf-8")
    empty_tet = Path(directory) / "empty-tetragon.jsonl"
    empty_tet.write_text("", encoding="utf-8")
    report = json.loads(subprocess.check_output([
        "cargo", "run", "--quiet", "-p", "ouros-netwatch", "--", "--json", "--ebom",
        "--opensnitch-log", str(log), "--tetragon-log", str(empty_tet)
    ], cwd=root))
    assert report["schema_version"] == "ouros.netwatch.v1"
    assert report["ebom"][0]["connections"] == 1
    assert report["anomalies"][0]["rule"] == "NON_STORE_EXEC_EGRESS"
    missing = subprocess.run([
        "cargo", "run", "--quiet", "-p", "ouros-netwatch", "--", "--json",
        "--tetragon-log", str(log.with_suffix(".missing"))
    ], cwd=root, capture_output=True, text=True, check=False)
    assert missing.returncode != 0, "explicit missing --tetragon-log must fail closed"
